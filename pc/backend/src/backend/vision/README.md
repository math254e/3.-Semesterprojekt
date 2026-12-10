the image used to find the grid has to be a .jpg file 

insert the file in the vision folder.

## Batch test input images

Put the JPEG images in `src/backend/vision/inputs`, then run this from `pc/backend`:

```sh
uv run python -m backend.vision.batch_test
```

The batch test requires both robot and end markers, reports each image as a pass or
failure with its reason, and prints totals and counts by failure reason.


open cv:
pip install opencv-python

