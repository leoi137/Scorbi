"""YOLOX (Megvii, Apache-2.0) set up for the item detector. One file for every run; the run is told by environment variables:

  SCORBI_DATA   the data folder (make_coco.py's <data dir>)
  SCORBI_RUN    the run's name: its folder under YOLOX_outputs/
  SCORBI_SIZE   nano (default) or tiny
  SCORBI_TRAIN  train_all.json (default) or train_photos.json
  SCORBI_VAL    val_photo.json (default) or val_render.json; with val_render.json the test size is the camera's 4:3
  SCORBI_EPOCHS 40 by default

Train (from the folder the outputs go in), starting from YOLOX's COCO weights:
  python -m yolox.tools.train -f yolox_exp.py -d 1 -b 64 --fp16 -c yolox_nano.pth
"""
import os

import torch.nn as nn
from yolox.exp import Exp as Base


class Exp(Base):
    def __init__(self):
        super().__init__()
        self.size = os.environ.get("SCORBI_SIZE", "nano")
        self.depth, self.width = 0.33, {"nano": 0.25, "tiny": 0.375}[self.size]
        self.num_classes = 10
        self.input_size, self.random_size = (416, 416), (10, 20)  # trained at 320 to 640 a side
        self.mosaic_scale, self.mosaic_prob, self.enable_mixup = (0.5, 1.5), 0.5, False  # as YOLOX sets its nano and tiny
        self.data_dir = os.environ["SCORBI_DATA"]
        self.train_ann = os.environ.get("SCORBI_TRAIN", "train_all.json")
        self.val_ann = os.environ.get("SCORBI_VAL", "val_photo.json")
        self.test_size = (320, 416) if self.val_ann == "val_render.json" else (416, 416)  # height, width
        self.max_epoch, self.no_aug_epochs, self.warmup_epochs = int(os.environ.get("SCORBI_EPOCHS", 40)), 5, 2
        self.eval_interval, self.data_num_workers = 5, 12
        self.exp_name = os.environ.get("SCORBI_RUN", "detector")

    def get_model(self, sublinear=False):
        def init(M):
            for m in M.modules():
                if isinstance(m, nn.BatchNorm2d):
                    m.eps, m.momentum = 1e-3, 0.03

        if "model" not in self.__dict__:
            from yolox.models import YOLOPAFPN, YOLOX, YOLOXHead

            thin = self.size == "nano"  # the nano's convolutions are depthwise; that is its main difference
            channels = [256, 512, 1024]
            self.model = YOLOX(YOLOPAFPN(self.depth, self.width, in_channels=channels, act=self.act, depthwise=thin),
                               YOLOXHead(self.num_classes, self.width, in_channels=channels, act=self.act, depthwise=thin))
        self.model.apply(init)
        self.model.head.initialize_biases(1e-2)
        return self.model

    def get_dataset(self, cache: bool = False, cache_type: str = "ram"):
        from yolox.data import COCODataset, TrainTransform

        return COCODataset(data_dir=self.data_dir, json_file=self.train_ann, name="", img_size=self.input_size,
                           preproc=TrainTransform(max_labels=50, flip_prob=self.flip_prob, hsv_prob=self.hsv_prob), cache=cache, cache_type=cache_type)

    def get_eval_dataset(self, **kwargs):
        from yolox.data import COCODataset, ValTransform

        return COCODataset(data_dir=self.data_dir, json_file=self.val_ann, name="", img_size=self.test_size, preproc=ValTransform(legacy=kwargs.get("legacy", False)))
