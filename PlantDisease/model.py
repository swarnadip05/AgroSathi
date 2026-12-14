import torch.nn as nn
from torchvision import models

def get_model(num_classes, pretrained=True):
    model = models.resnet50(pretrained=pretrained)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    return model
