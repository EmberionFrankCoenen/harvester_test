import time
import threading
import queue
from pathlib import Path
from harvesters.core import Harvester, DeviceInfo
from genicam.gentl import TimeoutException
import numpy as np
import cv2

cli_path = Path(r"C:/Program Files/MATRIX VISION/mvIMPACT Acquire/bin/x64/mvGenTLProducer.cti")

def get_node(node_map, name):
    try:
        return node_map.get_node(name)
    except Exception:
        print('error')
        return None

def input_thread(cmd_queue):
    """
    Reads user input asynchronously and pushes commands into a queue.
    """
    while True:
        cmd = input()
        cmd_queue.put(cmd)

def set_exposure(node_map, exposure_us):
    print(f"TODO: Implement set exposure time (AcquisitionControl.ExposureTime) to {exposure_us}")
    
def set_fps(node_map, fps):
    print(f"TODO: Implement set framerate (AcquisitionControl.AcquisitionFrameRate) to {fps}")


def convert_buffer_to_image(buffer):
    component = buffer.payload.components[0]

    width = component.width
    height = component.height
    data = component.data
    pixel_format = component.data_format

    frame = np.frombuffer(data, dtype=np.uint16)

    if pixel_format == "Mono16":
        frame = frame.reshape(height, width)

    else:
        raise RuntimeError(f"Unsupported pixel format: {pixel_format}")

    # ---- MAKE WRITABLE COPY ----
    frame = frame.copy()
    return frame


def main():
    
    h = Harvester()
    h.add_file(str(cli_path))
    start_time = time.time()

    print("looking for camera... (can take up to 75 seconds)")
    for attempt in range(15):
        h.update()
        dev_list = h.device_info_list

        if len(dev_list) != 0:
            break
        if time.time() - start_time > 75:
            raise Exception("No camera found")
        time.sleep(5)

    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            # ia = h.create_image_acquirer(0)
            ia = h.create(0)
            node_map = ia.device.node_map
            print(f"Connected to: {node_map.DeviceModelName.value}")
            
            break
        except:
            print(f"Something went wrong connecting to the camera, trying again, {attempt} of {max_attempts}")
            h.update()
            dev_list = h.device_info_list
            if len(dev_list) == 0:
                raise Exception("couldn't find to camera")
            time.sleep(1)
        if attempt - 1 == max_attempts:
            raise Exception("couldn't connect to camera")


    # Start streaming
    ia.start()
    print("Streaming started.")
    print("Commands:")
    print("  t <exposure_us>  → Set exposure time (µs)")
    print("  f <fps>          → Set frame rate")
    print("Press 'q' in image window to quit.")

    # Start input thread
    cmd_queue = queue.Queue()
    threading.Thread(target=input_thread, args=(cmd_queue,), daemon=True).start()

    try:
        while True:
            # Process user commands
            while not cmd_queue.empty():
                cmd = cmd_queue.get().strip()
                parts = cmd.split()

                if len(parts) == 2:
                    if parts[0] == "t":
                        set_exposure(node_map, float(parts[1]))
                    elif parts[0] == "f":
                        set_fps(node_map, float(parts[1]))
                    else:
                        print("[WARN] Unknown command")
                else:
                    print("[WARN] Invalid command format")


            # ---- Non-blocking fetch ----
            buffer = ia.try_fetch(timeout=3)
            if buffer is not None:
                with buffer:
                    frame = convert_buffer_to_image(buffer)
            
                    cv2.putText(frame, "foobar", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (0, 255, 0), 2)
                    cv2.imshow("GigE Vision Stream", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            time.sleep(0.001)
    
    except KeyboardInterrupt:
        print("Interrupted by user.")

    finally:
        # Stop acquisition
        ia.stop()
        ia.destroy()

        h.reset()

        cv2.destroyAllWindows()
        print("Streaming stopped. Disconnected.")

