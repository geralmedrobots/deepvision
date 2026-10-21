# BioVision project overview

BioVision is a Python application for camera-based visual capture and the selection of anatomical regions of interest.

## Main areas

- `camera_manager.py` manages camera input.
- `anatomical_selector.py` supports anatomical-region selection.
- `roi_editor.py` provides region-of-interest editing.
- `controller.py` coordinates the application workflow.
- `scenes/` contains the camera and form user-interface scenes.
- `tests/` contains automated smoke tests.

The repository also provides Docker and Makefile-based workflows for repeatable setup and execution.
