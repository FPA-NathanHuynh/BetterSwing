#include "FastIMU.h"
#include <Wire.h>

#define IMU_ADDRESS 0x6B    //Change to the address of the IMU
#define PERFORM_CALIBRATION //Comment to disable startup calibration
QMI8658 IMU;               //Change to the name of any supported IMU! 

// Currently supported IMUS: MPU9255 MPU9250 MPU6886 MPU6500 MPU6050 ICM20689 ICM20690 BMI055 BMX055 BMI160 LSM6DS3 LSM6DSL QMI8658

calData calib = { 0 };  //Calibration data
AccelData accelData;    //Sensor data
GyroData gyroData;
MagData magData;



void setup() {
  Serial.begin(9600);
  while (!Serial) {
    ;
  }
  

  Wire.begin(18, 19);
  Wire.setClock(400000); //400khz clock

  int err = IMU.init(calib, IMU_ADDRESS);
  if (err != 0) {
    Serial.printf("Error initializing IMU: %d\n", err);
    while (true) {
      ;
    }
  }
  
#ifdef PERFORM_CALIBRATION
  Serial.println("FastIMU calibration & data example");
  if (IMU.hasMagnetometer()) {
    delay(1000);
    Serial.println("Move IMU in figure 8 pattern until done.");
    delay(3000);
    IMU.calibrateMag(&calib);
    Serial.println("Magnetic calibration done!");
  }

  Serial.println("Keep IMU level.");
  delay(1000);
  IMU.calibrateAccelGyro(&calib);
  Serial.println("Calibration done!");
  Serial.printf("Accel biases X/Y/Z: %7.0f, %7.0f, %7.0f\n", calib.accelBias[0], calib.accelBias[1], calib.accelBias[2]);
  Serial.printf("Gyro biases X/Y/Z: %7.0f, %7.0f, %7.0f\n", calib.gyroBias[0], calib.gyroBias[1], calib.gyroBias[2]);
  if (IMU.hasMagnetometer()) {
    Serial.printf("Mag biases X/Y/Z: %7.0f, %7.0f, %7.0f\n", calib.magBias[0], calib.magBias[1], calib.magBias[2]);
    Serial.printf("Mag Scale X/Y/Z: %7.0f, %7.0f, %7.0f\n", calib.magScale[0], calib.magScale[1], calib.magScale[2]);
  }
  IMU.init(calib, IMU_ADDRESS);
#endif

  //err = IMU.setGyroRange(500);      //USE THESE TO SET THE RANGE, IF AN INVALID RANGE IS SET IT WILL RETURN -1
  //err = IMU.setAccelRange(2);       //THESE TWO SET THE GYRO RANGE TO ±500 DPS AND THE ACCELEROMETER RANGE TO ±2g
  
  if (err != 0) {
    Serial.printf("Error Setting range: %d\n", err);
    while (true) {
      ;
    }
  }
}

void loop() {
  IMU.update();
  IMU.getAccel(&accelData);
  IMU.getGyro(&gyroData);

  // Serial.printf("availableForWrite %d", Serial.availableForWrite());
  
  // Send raw data as CSV: accX,accY,accZ,gyroX,gyroY,gyroZ
  Serial.printf("%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n",
                accelData.accelX, accelData.accelY, accelData.accelZ,
                gyroData.gyroX, gyroData.gyroY, gyroData.gyroZ);
  // delay(10);
}
