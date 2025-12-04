import pyaudio
import numpy as np
import wave
from pyfilterbank.splweighting import a_weighting_coeffs_design
from scipy.signal import lfilter
import os
import datetime
import time
import subprocess
import RPi.GPIO as GPIO
import time
from rpi_lcd import LCD

# initialize LCD
lcd = LCD()

pin_led = 23
GPIO.setmode(GPIO.BCM)  # use physical pin numbering
GPIO.setup(pin_led, GPIO.OUT, initial=GPIO.LOW)

# Constants
FORMAT = pyaudio.paFloat32
CHANNELS = 1
RATE = 44100
CHUNK_SIZE = 11025
DEVICE_IDX = 0
GAIN = 35

# coefficients for A-weighting filter
b, a = a_weighting_coeffs_design(RATE)

def db_level(signal, C=0.9):
    p_ref = 0.000002
    level = 20 * np.log10(np.sqrt(np.mean(np.power(signal, 2))) / p_ref) + C
    return level

def callback(in_data, frame_count, time_info, status):
    global b, a, csv_file

    x = np.frombuffer(in_data, dtype=np.float32)
    x_filt = lfilter(b, a, x)  # A-weighting
    
    La = db_level(x_filt)
    L = db_level(x)
    
    csv_file.write(f"{datetime.datetime.now()},{La:.2f},{L:.2f}\n")
    
    # Display SPL (La) on the LCD
    lcd.clear() 
    lcd.text(f"SPL (A): {La:.2f} dB", 1)
    lcd.text(f"SPL (Z): {L:.2f} dB", 2)

    return (in_data, pyaudio.paContinue)

def record_audio(csv_filename):
    global csv_file
    csv_file = open(csv_filename, 'w')
    csv_file.write('Time,LA,LZ\n')

    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK_SIZE,
                    input_device_index=DEVICE_IDX,
                    stream_callback=callback)

    try:
        print("Recording... Press CTRL+C to stop.")
        stream.start_stream()
        while True:
            time.sleep(0.1)  # prevent blocking
    except KeyboardInterrupt:
        print("Finished recording!")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        csv_file.close()
        print(f"\nFile stored in {os.path.abspath(csv_filename)}")

def csv_folder(csv_filename):
    date = datetime.datetime.now()
    log_path = "/home/pi/scripts_2023/santi_2024/logs_spl"

    folder_name = datetime.datetime.strftime(date, '%Y%m%d') + '/'
    folder_path = os.path.join(log_path, folder_name)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

    csv_log_path = os.path.join(folder_path, csv_filename)

    return csv_log_path

def main():
    try:
        print("Starting process!\n")
        lcd.text("Starting SPL", 1)
        lcd.text("program", 2)

        GPIO.output(pin_led, GPIO.HIGH)  # turn on LED
        FILENAME_CSV = datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.csv'
        
        csv_full_path = csv_folder(FILENAME_CSV)
        record_audio(csv_full_path)
    finally:
        GPIO.output(pin_led, GPIO.LOW)  # turn off LED when done
        GPIO.cleanup()

if __name__ == "__main__":
    main()
