import cv2
import os

print('cv2', cv2.__version__)
backends = [('DSHOW', cv2.CAP_DSHOW), ('MSMF', cv2.CAP_MSMF), ('ANY', cv2.CAP_ANY)]
for name, backend in backends:
    cap = cv2.VideoCapture(0, backend)
    print(f'\nBackend {name}: opened={cap.isOpened()}')
    if cap.isOpened():
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        fps = cap.get(cv2.CAP_PROP_FPS)
        print('  width', width, 'height', height, 'fps', fps)
        ret, frame = cap.read()
        print('  ret', ret, 'frame', None if frame is None else (frame.shape, frame.dtype, frame.min(), frame.max()))
        if ret and frame is not None:
            path = f'cam_test_{name}.png'
            cv2.imwrite(path, frame)
            print('  saved', path)
        cap.release()
    else:
        cap.release()
