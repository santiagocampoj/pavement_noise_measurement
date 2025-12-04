import serial
import time
from pynmeagps import NMEAReader
import datetime
import os
import RPi.GPIO as GPIO
# from rpi_lcd import LCD

# initialize LCD
# lcd = LCD()

pin_led = 23
GPIO.setmode(GPIO.BCM) # Use physical pin numbering
GPIO.setup(pin_led, GPIO.OUT, initial=GPIO.LOW) 

# create folder
date = datetime.datetime.now()
logs_folder = '/home/pi/scripts_2023/santi_2024/logs_gps/' + datetime.datetime.strftime(date,'%Y%m%d') + '/'
if not(os.path.exists(logs_folder)):
    os.makedirs(logs_folder)

# connect to serial of gps
# ser = serial.Serial("/dev/ttyAMA0", baudrate=9600)
ser = serial.Serial("/dev/ttyAMA0", baudrate=9600, rtscts=True) #  flow control (RTS/CTS) has to improved the communication stability between the rp and the gps

# create csv file
now = datetime.datetime.now()
FILENAME_GPS = datetime.datetime.strftime(now, '%Y%m%d_%H%M%S') + '_gps.csv'
gf = open(os.path.join(logs_folder, FILENAME_GPS), 'w', encoding='UTF-8')

print("Starting GPS program")
# lcd.text("Starting GPS", 1)
# lcd.text("program", 2)

#Write header
gf.write("system_date,lat,lon,speed\n")

while True:
    msg = ser.read(ser.in_waiting)
    decoded_msg = msg.decode("latin1")
    # init variables
    lat = 0
    lon = 0
    speed = 0

    for i,line in enumerate(decoded_msg.split("\n")):
      try:
          if "GPVTG" in line:
              parsed_msg = NMEAReader.parse(line)
              speed = parsed_msg.sogk
          if "GPGGA" in line:
              parsed_msg = NMEAReader.parse(line)
              lat = parsed_msg.lat
              lon = parsed_msg.lon
      except Exception as e:
          print(f"Error parsing GPS data: {e}")
        #   lcd.clear()
        #   lcd.text(f"Error parsing GPS data", 1)
        #   lcd.clear()
          pass
    system_date = datetime.datetime.now()
    
    try:
        # lcd.clear()
        # lcd.text(f"Lat: {lat:.5f}", 1)
        # lcd.text(f"Lon: {lon:.5f}", 2)
        print("Try")
    except Exception as e:
        print(f"Error displaying GPS data: {e}")
        pass


    # write to file
    gf.write(f"{system_date},")
    gf.write(f"{lat},")
    gf.write(f"{lon},")
    gf.write(f"{speed}\n")

    # #Nlynk
    GPIO.output(pin_led, GPIO.HIGH) # Turn on
    time.sleep(0.5) # Sleep for 1 second
    GPIO.output(pin_led, GPIO.LOW) # Turn off
    time.sleep(0.5) # Sleep for 1 second
    
    # printing for debugging
    print(f"Date {system_date}\t Latitude {lat}\t Longitude {lon}\t Speed {speed}")
