import sys
import shutil
import argparse
from pathlib import Path
from PIL import Image, ImageOps

# --- 설정 변수 ---
# 원본 이미지가 있는 디렉토리
SRC_DIR = Path("/mnt/vc-nfs/sshan/small-weak-UVA-object-dataset/LR_testImagesx2")
# 처리할 파일 목록을 참조할 디렉토리
REF_DIR = Path("/home/sshan/project/UAV_small_object_detection/inference_outputs/images")
# 결과물이 저장될 최상위 디렉토리
DEST_ROOT = Path("/mnt/vc-nfs/sshan/small-weak-UVA-object-dataset/LR_testImages_upscaled2x")
# 처리할 이미지 확장자
VALID_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp", '.xml'}


def upscale_image(in_path: Path, out_path: Path, scale: int):
    """지정된 비율로 이미지를 확대(upscale)하고 저장합니다."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with Image.open(in_path) as img:
            img = ImageOps.exif_transpose(img)
            w, h = img.size
            new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
            img = img.resize(new_size, resample=Image.BICUBIC)
            
            if img.mode in ("RGBA", "LA") and out_path.suffix.lower() in (".jpg", ".jpeg"):
                img = img.convert("RGB")
                
            img.save(out_path)
    except Exception as e:
        print(f"ERROR processing {in_path}: {e}", file=sys.stderr)


def copy_file(in_path: Path, out_path: Path):
    """파일을 그대로 복사합니다."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copy2(in_path, out_path)
    except Exception as e:
        print(f"ERROR copying {in_path}: {e}", file=sys.stderr)


def main(args):
    """참조 디렉토리의 파일 목록을 기반으로 이미지를 확대하거나 복사합니다."""
    # 1. 필수 디렉토리 존재 여부 확인
    if not SRC_DIR.is_dir():
        print(f"Source directory does not exist: {SRC_DIR}", file=sys.stderr)
        return
    if not REF_DIR.is_dir():
        print(f"Reference directory does not exist: {REF_DIR}", file=sys.stderr)
        return

    # 2. 참조 파일 이름 목록 생성
    ref_filenames = {p.stem for p in REF_DIR.glob("*") if p.is_file()}
    print(f"Found {len(ref_filenames)} files to process in '{REF_DIR}'.")
    
    if not ref_filenames:
        print("No files to process. Exiting.")
        return

    count = 0
    print(f"Starting action: '{args.action}'...")
    # 3. 소스 디렉토리 순회 및 처리
    print(ref_filenames)
    for p in SRC_DIR.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in VALID_EXTS:
            continue
        
        # [핵심] 현재 파일 이름이 참조 목록에 있는지 확인
        if p.stem.split('_')[0] not in ref_filenames:
            continue

        # 출력 경로 생성
        relative_path = p.relative_to(SRC_DIR)
        dest = DEST_ROOT / relative_path

        # [핵심] 인자에 따라 다른 함수 호출
        if args.action == 'upscale':
            upscale_image(p, dest, scale=args.scale)
        elif args.action == 'copy':
            copy_file(p, dest)
            
        count += 1
        if count % 100 == 0:
            print(f"Processed {count} files...")
            
    print("-" * 30)
    print("Processing complete.")
    print(f"Source directory: {SRC_DIR}")
    print(f"Output directory: {DEST_ROOT}")
    print(f"Total files processed: {count}")


if __name__ == "__main__":
    # 커맨드 라인 인자 파서 설정
    parser = argparse.ArgumentParser(
        description="Upscale or copy images based on a reference directory."
    )
    parser.add_argument(
        '--action', 
        type=str, 
        choices=['upscale', 'copy'], 
        default='upscale', 
        help='Action to perform: "upscale" the images or simply "copy" them.'
    )
    parser.add_argument(
        '--scale', 
        type=int, 
        default=2, 
        help='The scaling factor for the upscale action.'
    )
    
    args = parser.parse_args()
    main(args)