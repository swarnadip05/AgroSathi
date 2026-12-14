import streamlit as st
import torch
from torchvision import transforms
from PIL import Image
from model import get_model

# Load model
checkpoint = torch.load("plant_disease_model.pth", map_location="cpu")
class_to_idx = checkpoint["class_to_idx"]
idx_to_class = {v: k for k, v in class_to_idx.items()}

model = get_model(num_classes=len(class_to_idx), pretrained=False)
model.load_state_dict(checkpoint["model_state"])
model.eval()

# Image transform
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

st.title("🌱 Plant Disease Detection")
st.write("Upload a plant leaf image to detect its disease.")

uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "png", "jpeg"])

if uploaded_file is not None:
    img = Image.open(uploaded_file).convert("RGB")
    st.image(img, caption="Uploaded Image", use_container_width=True)

    # Preprocess
    input_tensor = transform(img).unsqueeze(0)

    # Predict
    with torch.no_grad():
        outputs = model(input_tensor)
        _, predicted = torch.max(outputs, 1)
        predicted_class = idx_to_class[predicted.item()]

    st.success(f"✅ Predicted Disease: **{predicted_class}**")
