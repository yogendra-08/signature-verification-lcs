"""Generate synthetic SAMPLE signature images (not real signatures)."""
import cv2, numpy as np, os, sys
FONTS=[cv2.FONT_HERSHEY_SCRIPT_COMPLEX, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX]
def make(text, seed, font=0, jitter=1.0, color=(110,40,20)):
    rng=np.random.default_rng(seed)
    img=np.full((300,700,3),255,np.uint8)
    th=int(rng.integers(2,4))
    cv2.putText(img,text,(40,170),FONTS[font],3.2,color,th,cv2.LINE_AA)
    pts=np.array([[60,215],[200,190],[340,225],[520,185]],np.float32)
    cv2.polylines(img,[pts.astype(np.int32)],False,color,th,cv2.LINE_AA)
    ang=rng.normal(0,2.5*jitter); sc=1+rng.normal(0,0.04*jitter)
    M=cv2.getRotationMatrix2D((350,150),ang,sc); M[:,2]+=rng.normal(0,8*jitter,2)
    img=cv2.warpAffine(img,M,(700,300),borderValue=(255,255,255))
    # elastic wobble
    dx=cv2.GaussianBlur(rng.normal(0,1,(300,700)).astype(np.float32),(0,0),25)*60*jitter
    dy=cv2.GaussianBlur(rng.normal(0,1,(300,700)).astype(np.float32),(0,0),25)*60*jitter
    gx,gy=np.meshgrid(np.arange(700),np.arange(300))
    img=cv2.remap(img,(gx+dx).astype(np.float32),(gy+dy).astype(np.float32),cv2.INTER_LINEAR,borderValue=(255,255,255))
    img=np.clip(img.astype(np.int16)+rng.normal(0,6,img.shape),0,255).astype(np.uint8)
    return img


if __name__ == "__main__":
    # Generates SYNTHETIC sample signatures (OpenCV script font + random distortion).
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample_data")
    os.makedirs(out, exist_ok=True)
    jobs = {
        "SAMPLE_reference_YBhange.png": ("Y Bhange", 1, 0),
        "SAMPLE_test_genuine_YBhange_1.png": ("Y Bhange", 2, 0),
        "SAMPLE_test_genuine_YBhange_2.png": ("Y Bhange", 3, 0),
        "SAMPLE_test_forged_AKumar.png": ("A Kumar", 2, 0),
        "SAMPLE_test_forged_SPatil.png": ("S Patil", 2, 1),
    }
    for name, (text, seed, font) in jobs.items():
        cv2.imwrite(os.path.join(out, name), make(text, seed, font, jitter=0.6))
    cv2.imwrite(os.path.join(out, "SAMPLE_invalid_blank.png"), np.full((200, 400, 3), 255, np.uint8))
    print("written to", out)
