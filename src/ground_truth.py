import os
import cv2
import numpy as np
import xml.etree.ElementTree as ET
from pathlib import Path
from config import (
    NUM_CLASSES, DEVICE, CLASSES
)

# --- 설정 ---

np.random.seed(42)

# 1. 경로 설정
IMAGE_DIR = Path('/mnt/vc-nfs/sshan/small-weak-UVA-object-dataset/HR_testImages')      # 원본 이미지 폴더
ANNOT_DIR = Path('/mnt/vc-nfs/sshan/small-weak-UVA-object-dataset/Annotations') # XML 어노테이션 폴더
OUTPUT_DIR = Path('/mnt/vc-nfs/sshan/small-weak-UVA-object-dataset/HR_testImages_ground_truth')     # 결과 저장 폴더

# 2. 시각화 색상 설정 (BGR 순서)
FONT = cv2.FONT_HERSHEY_SIMPLEX

# 결과 저장 폴더 생성
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COLORS = np.random.uniform(0, 255, size=(len(CLASSES), 3))

def draw_boxes_from_xml(image, xml_path):
    """XML 파일에서 바운딩 박스를 파싱하여 이미지에 그립니다."""
    # XML 파일이 없으면 원본 이미지를 그대로 반환
    if not xml_path.exists():
        print(f"Warning: Annotation file not found: {xml_path.name}, skipping.")
        return image

    tree = ET.parse(xml_path)
    root = tree.getroot()

    # XML 파일 내의 모든 'object' 태그를 찾아서 반복
    for member in root.findall('object'):
        class_name = member.find('name').text
        
        # 바운딩 박스 좌표 파싱
        bndbox = member.find('bndbox')
        xmin = int(bndbox.find('xmin').text)
        ymin = int(bndbox.find('ymin').text)
        xmax = int(bndbox.find('xmax').text)
        ymax = int(bndbox.find('ymax').text)

        BOX_COLOR = COLORS[CLASSES.index(class_name)]

        # 이미지에 사각형 그리기
        cv2.rectangle(image, (xmin, ymin), (xmax, ymax), BOX_COLOR, 2)
        # 사각형 위에 클래스 이름 텍스트 쓰기
        cv2.putText(image, class_name, (xmin, ymin - 10), FONT, 0.8, BOX_COLOR, 2)
    
    return image


# --- 메인 실행 루프 ---
# 이미지 폴더에서 모든 이미지 파일 경로 가져오기
image_paths = list(IMAGE_DIR.glob('*.jpg')) + list(IMAGE_DIR.glob('*.png'))

print(f"Found {len(image_paths)} images to process...")

for image_path in image_paths:
    # 1. 원본 이미지 읽기
    image = cv2.imread(str(image_path))
    
    # 2. 이미지 이름에 맞는 XML 파일 경로 찾기
    xml_filename = f"{image_path.stem}.xml"
    xml_path = ANNOT_DIR / xml_filename
    
    # 3. XML 파일의 정보를 이미지에 그리기
    image_with_boxes = draw_boxes_from_xml(image, xml_path)
    
    # 4. 결과 이미지 저장
    output_path = OUTPUT_DIR / image_path.name
    cv2.imwrite(str(output_path), image_with_boxes)
    print(f"Processed and saved: {output_path}")

print("\nAll images processed successfully!")
print(f"Results saved in: {OUTPUT_DIR}")