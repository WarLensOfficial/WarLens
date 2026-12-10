"""Extract airplane instance masks for WarLens photo composition."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, ImageDraw

COLORS = [(46,212,243), (249,154,47), (173,102,247), (102,231,119),
          (253,88,158), (245,223,69), (93,140,255), (233,229,226)]


def load_photo(image, prompts):
    configuration = json.loads(prompts.read_text(encoding='utf-8')) if prompts else {}
    with Image.open(image) as source:
        photo = source.convert('RGB')
    crop = configuration.get('crop_xyxy', [0, 0, photo.width, photo.height])
    left, top, right, bottom = crop
    if not (0 <= left < right <= photo.width and 0 <= top < bottom <= photo.height):
        raise ValueError('Crop must be inside the source image')
    aircraft = configuration.get('aircraft', [])
    if len(aircraft) > 254:
        raise ValueError('The instance map supports at most 254 aircraft')
    for item in aircraft:
        if not item.get('points'):
            raise ValueError('Each aircraft needs at least one visible foreground point')
        for x, y in item['points'] + item.get('negative_points', []):
            if not (isinstance(x, int) and isinstance(y, int) and 0 <= x < right-left and 0 <= y < bottom-top):
                raise ValueError(f'Point {(x,y)} must use integer coordinates inside the cropped image')
    return photo.crop(tuple(crop)), crop, aircraft


def anchor_hits(masks, points):
    points = np.asarray(points, dtype=int)
    return masks[..., points[:,1], points[:,0]].sum(axis=-1)


def matches(masks, aircraft, index):
    points = aircraft[index]['points']
    eligible = anchor_hits(masks, points) >= min(2, len(points))
    for neighbor, item in enumerate(aircraft):
        if neighbor != index:
            eligible &= anchor_hits(masks, item['points']) < min(2, len(item['points']))
    excluded = aircraft[index].get('negative_points', [])
    if excluded:
        eligible &= anchor_hits(masks, excluded) == 0
    return np.flatnonzero(eligible)


def repair_masks(photo, aircraft, pending, checkpoint, device):
    import torch
    from transformers import Sam2ImageProcessorFast, Sam2Model, Sam2Processor

    model = Sam2Model.from_pretrained(checkpoint, local_files_only=True).eval().to(device)
    processor = Sam2Processor(image_processor=Sam2ImageProcessorFast.from_pretrained(checkpoint, local_files_only=True))
    points, labels = [], []
    for index in pending:
        item = aircraft[index]
        negative = item.get('negative_points', []) + [
            other['points'][len(other['points'])//2] for j, other in enumerate(aircraft) if j != index
        ]
        points.append(item['points'] + negative)
        labels.append([1]*len(item['points']) + [0]*len(negative))
    inputs = processor(images=photo, input_points=[points], input_labels=[labels], return_tensors='pt').to(device)
    with torch.inference_mode():
        prediction = model(**inputs, multimask_output=True)
        options = processor.post_process_masks(prediction.pred_masks.cpu(), inputs['original_sizes'].cpu())[0].numpy()
    for index, choices, scores in zip(pending, options, prediction.iou_scores[0].cpu().numpy()):
        eligible = matches(choices, aircraft, index)
        if len(eligible):
            yield index, choices[eligible[np.argmax(scores[eligible])]]


def overlay(photo, masks):
    pixels = np.asarray(photo, dtype=np.float32).copy()
    for index, mask in enumerate(masks):
        pixels[mask] = pixels[mask]*.43 + np.asarray(COLORS[index % len(COLORS)])*.57
    return Image.fromarray(pixels.astype('uint8'))


def measure(photo, masks, sources, output):
    pixel_count = masks.sum(axis=0)
    instance_ids = np.zeros((photo.height, photo.width), dtype='uint8')
    visual = overlay(photo, masks)
    draw = ImageDraw.Draw(visual)
    rows = []
    for i, (mask, source) in enumerate(zip(masks, sources), 1):
        y, x = np.nonzero(mask)
        row = dict(id=i, source=source, status='candidate' if source == 'yolo_unmatched' else 'matched')
        if not len(x):
            rows.append(dict(row, status='unresolved'))
            continue
        x0, x1 = int(x.min()), int(x.max())+1
        y0, y1 = int(y.min()), int(y.max())+1
        middle = (x0+x1)//2
        band = np.flatnonzero(mask[:, max(0,middle-4):middle+5].any(axis=1))
        center_y = float(np.median(band)) if len(band) else float(np.median(y))
        overlap = int(np.count_nonzero(mask & (pixel_count>1)))
        row.update(mask_bbox=[x0,y0,x1,y1], center_xy=[(x0+x1)/2,center_y], width_px=x1-x0,
                   overlaps_px=overlap, overlap_fraction=round(overlap/len(x),4),
                   touches_frame=x0==0 or y0==0 or x1==photo.width or y1==photo.height)
        if overlap/len(x) >= .10:
            row['status'] = 'needs_review'
        rows.append(row)
        instance_ids[mask & (pixel_count==1)] = i
        draw.text((middle, int(center_y)), str(i), fill='white', font_size=18, stroke_width=2, stroke_fill='black')
    instance_ids[pixel_count>1] = 255
    Image.fromarray(instance_ids).save(output/'instance_ids.png')
    visual.save(output/'segmentation.jpg', quality=95)
    return rows, int(np.count_nonzero(pixel_count>1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--yolo-weights', type=Path, required=True)
    parser.add_argument('--prompts', type=Path)
    parser.add_argument('--sam-checkpoint', type=Path)
    parser.add_argument('--image-size', type=int, default=1280)
    parser.add_argument('--confidence', type=float, default=.25)
    parser.add_argument('--device', default='cuda:0')
    args = parser.parse_args()
    start = perf_counter()
    photo, crop, aircraft = load_photo(args.image, args.prompts)
    args.yolo_weights.resolve(strict=True)
    if args.sam_checkpoint:
        args.sam_checkpoint.resolve(strict=True)
    from ultralytics import YOLO

    result, = YOLO(args.yolo_weights).predict(photo, device=args.device, classes=[4], imgsz=args.image_size,
                                             conf=args.confidence, retina_masks=True, verbose=False)
    raw = result.masks.data.cpu().numpy() > 0 if result.masks is not None else np.empty((0,photo.height,photo.width),dtype=bool)
    if len(raw)>254:
        raise ValueError('More than 254 YOLO candidates; use a tighter crop or confidence threshold')
    masks, sources = raw, ['yolo_unmatched']*len(raw)
    if aircraft:
        masks = np.zeros((len(aircraft),photo.height,photo.width),dtype=bool)
        sources = ['unresolved']*len(aircraft)
        candidates = [matches(raw, aircraft, index) for index in range(len(aircraft))]
        for index, ids in enumerate(candidates):
            if len(ids)==1 and sum(ids[0] in other for other in candidates)==1:
                masks[index], sources[index] = raw[ids[0]], 'yolo'
        pending = [i for i, source in enumerate(sources) if source == 'unresolved']
        if pending and args.sam_checkpoint:
            for index, mask in repair_masks(photo, aircraft, pending, args.sam_checkpoint, args.device):
                masks[index], sources[index] = mask, 'sam2_prompted'
    args.output.mkdir(parents=True, exist_ok=False)
    rows, overlap = measure(photo, masks, sources, args.output)
    overlay(photo, raw).save(args.output/'yolo.jpg',quality=95)
    np.savez_compressed(args.output/'masks.npz', masks=masks, yolo=raw)
    summary = dict(image_size=list(photo.size), crop_xyxy=crop, prompt_aircraft=aircraft,
                   mode='prompt_verified' if aircraft else 'candidate_only', yolo_masks=len(raw), aircraft=rows,
                   overlap_px=overlap, seconds=round(perf_counter()-start,3), image_size_parameter=args.image_size,
                   confidence_parameter=args.confidence, device=args.device)
    (args.output/'segmentation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(f'YOLO candidates: {len(raw)}; outputs: {len(rows)}; unresolved: {sources.count("unresolved")}')


if __name__ == '__main__':
    main()
