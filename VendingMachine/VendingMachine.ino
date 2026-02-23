#include <Servo.h> 
#include <Adafruit_TFTLCD.h> 
#include <Adafruit_GFX.h>    
#include <TouchScreen.h>

// LCD Pin Definitions
#define LCD_CS A3 
#define LCD_CD A2 
#define LCD_WR A1 
#define LCD_RD A0 
#define LCD_RESET A4 

// Touchscreen calibration values
#define TS_MINX 204
#define TS_MINY 195
#define TS_MAXX 948
#define TS_MAXY 910

// Touchscreen pin definitions
#define YP A2  // must be an analog pin, use "An" notation!
#define XM A3  // must be an analog pin, use "An" notation!
#define YM 8   // can be a digital pin
#define XP 9   // can be a digital pin

// Color definitions
#define BLACK   0x0000
#define BLUE    0x001F
#define RED     0xF800
#define GREEN   0x07E0
#define CYAN    0x07FF
#define MAGENTA 0xF81F
#define YELLOW  0xFFE0
#define WHITE   0xFFFF

// Product choice labels
#define CHOICE1   "A"
#define CHOICE2   "B"
#define CHOICE3   "C"
#define CHOICE4   "D"

// Servo delay time in milliseconds
#define SERVODELAY 5000

// Coin acceptor configuration
#define COIN_PIN 21
#define TARGET_CENTS 50

// Servo pin definitions (improvement: extracted to constants)
#define SERVO1_PIN 45
#define SERVO2_PIN 46
#define SERVO3_PIN 50
#define SERVO4_PIN 52

// Button area coordinates (improvement: extracted to constants for maintainability)
#define BUTTON1_X_MIN 10
#define BUTTON1_X_MAX 145
#define BUTTON1_Y_MIN 80
#define BUTTON1_Y_MAX 140

#define BUTTON2_X_MIN 175
#define BUTTON2_X_MAX 310
#define BUTTON2_Y_MIN 80
#define BUTTON2_Y_MAX 140

#define BUTTON3_X_MIN 10
#define BUTTON3_X_MAX 145
#define BUTTON3_Y_MIN 160
#define BUTTON3_Y_MAX 220

#define BUTTON4_X_MIN 175
#define BUTTON4_X_MAX 310
#define BUTTON4_Y_MIN 160
#define BUTTON4_Y_MAX 220

// Constants
Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;

// Variables
volatile int cents = 0;
int credits = 0;
boolean buttonEnabled = true;

Adafruit_TFTLCD tft(LCD_CS, LCD_CD, LCD_WR, LCD_RD, LCD_RESET);
TouchScreen ts = TouchScreen(XP, YP, XM, YM, 300);

void setup() 
{ 
  Serial.begin(9600);
  attachInterrupt(digitalPinToInterrupt(COIN_PIN), coinInterrupt, RISING);
  Serial.print("Starting...");
  
  tft.reset();
  tft.begin(0x9341);
  tft.setRotation(3);

  clear_LCD();

  tft.setCursor(30,30);
  tft.setTextColor(WHITE);
  tft.setTextSize(3);
  tft.print("Vending Machine");
  
  tft.setCursor(20,90);
  tft.setTextColor(RED);
  tft.setTextSize(3);
  tft.print("@NickySlicksHaha");
  
  // Create Subscribe Button
  tft.fillRect(40,180, 235, 40, RED);
  tft.drawRect(40,180,235,40,WHITE);
  tft.setCursor(55,188);
  tft.setTextColor(WHITE);
  tft.setTextSize(3);
  tft.print("Subscribe :)");

  delay(2000);
  waitingForCredit();
  updateCredits();
} 

// Main loop
void loop() 
{
  // If we've hit our target amount of coins, increment our credits and reset the cents counter
  if (cents >= TARGET_CENTS) {
    credits = credits + 1;
    cents = cents - TARGET_CENTS;
  }

  // Now, write your own cool code here that triggers an event when the player has credits!
  if (credits > 0) {
      drawChoices();
      findButton();
      reset(); 
  }
  delay(1000);
}

void reset(){
  credits = 0;
  waitingForCredit();
  buttonEnabled = true;
  updateCredits();  
}

void findButton(){
  while(1){
    TSPoint p = ts.getPoint();  // Get touch point
    if (p.z > ts.pressureThreshhold) {
     
     p.x = map(p.x, TS_MAXX, TS_MINX, 0, 320);
     p.y = map(p.y, TS_MAXY, TS_MINY, 0, 240);
         
     // Button 1 (Choice A)
     if(p.x >= BUTTON1_X_MIN && p.x <= BUTTON1_X_MAX && 
        p.y >= BUTTON1_Y_MIN && p.y <= BUTTON1_Y_MAX && buttonEnabled) {
      buttonEnabled = false; // Disable button
          
      // This is important, because the libraries are sharing pins
      pinMode(XM, OUTPUT);
      pinMode(YP, OUTPUT);
      clear_LCD();      
      thanks();
      Servo1();
      break;
     }

     // Button 2 (Choice B)
     if(p.x >= BUTTON2_X_MIN && p.x <= BUTTON2_X_MAX && 
        p.y >= BUTTON2_Y_MIN && p.y <= BUTTON2_Y_MAX && buttonEnabled) {
      buttonEnabled = false; // Disable button
          
      // This is important, because the libraries are sharing pins
      pinMode(XM, OUTPUT);
      pinMode(YP, OUTPUT);
      
      clear_LCD();      
      thanks();
      Servo2();
      break;
     }

     // Button 3 (Choice C)
     if(p.x >= BUTTON3_X_MIN && p.x <= BUTTON3_X_MAX && 
        p.y >= BUTTON3_Y_MIN && p.y <= BUTTON3_Y_MAX && buttonEnabled) {
      buttonEnabled = false; // Disable button
          
      // This is important, because the libraries are sharing pins
      pinMode(XM, OUTPUT);
      pinMode(YP, OUTPUT);  
      clear_LCD();      
      thanks();
      Servo3();
      break;
     }

     // Button 4 (Choice D)
     if(p.x >= BUTTON4_X_MIN && p.x <= BUTTON4_X_MAX && 
        p.y >= BUTTON4_Y_MIN && p.y <= BUTTON4_Y_MAX && buttonEnabled) {
      buttonEnabled = false; // Disable button
          
      // This is important, because the libraries are sharing pins
      pinMode(XM, OUTPUT);
      pinMode(YP, OUTPUT);
      clear_LCD();      
      thanks();
      Servo4();
      break;
     }
     delay(10);  
    }
  }
}

void clear_LCD(){
    // Erase the screen
    tft.fillScreen(BLACK);      
    // Draw frame
    tft.drawRect(0,0,319,240,WHITE);
}

void thanks(){
    tft.setCursor(80,80);
    tft.setTextColor(WHITE);
    tft.setTextSize(3);
    tft.print("THANKS!");
}

// Activate Servo 1
void Servo1(){
      servo1.attach(SERVO1_PIN);
      delay(SERVODELAY);
      servo1.detach();  
}

// Activate Servo 2
void Servo2(){
      servo2.attach(SERVO2_PIN);
      delay(SERVODELAY);
      servo2.detach();  
}

// Activate Servo 3
void Servo3(){
      servo3.attach(SERVO3_PIN);
      delay(SERVODELAY);  
      servo3.detach();
}

// Activate Servo 4
void Servo4(){
      servo4.attach(SERVO4_PIN);
      delay(SERVODELAY);
      servo4.detach();  
}

// Interrupt service routine
void coinInterrupt(){ 
  // Each time a pulse is sent from the coin acceptor, interrupt main loop to add 1 cent and flip on the LED
  cents = cents + 1;
  updateCredits(); 
}

void waitingForCredit(){
  clear_LCD();

  tft.setCursor(50,40);
  tft.setTextColor(WHITE);
  tft.setTextSize(3);
  tft.print("Insert $0.50");
  tft.setCursor(95,90);
  tft.setTextColor(WHITE);
  tft.setTextSize(3);
  tft.print("Credit:");
}

void updateCredits(){
  // Create Red Button
  tft.fillRect(70,140, 155, 40, RED);
  tft.drawRect(70,140,155,40,WHITE);
  tft.setTextColor(WHITE);
  tft.setTextSize(3);
  if(cents == 0){
    tft.setCursor(105,148);
    tft.print("$0.00");
  }
  else{
    tft.setCursor(105,148);
    tft.print("$0.");
    tft.setCursor(160,148);
    tft.print(cents);
  }
}

void drawChoices(){
      clear_LCD();
    
      // Title
      tft.setCursor(60,20);
      tft.setTextColor(WHITE);
      tft.setTextSize(3);
      tft.print("Credits: 1");
      
      tft.fillRect(BUTTON1_X_MIN,BUTTON1_Y_MIN,135, 60, RED);
      tft.drawRect(BUTTON1_X_MIN,BUTTON1_Y_MIN,135,60,WHITE);
      tft.setTextColor(WHITE);
      tft.setTextSize(3);
      tft.setCursor(70,95);
      tft.print(CHOICE1);

      tft.fillRect(BUTTON2_X_MIN,BUTTON2_Y_MIN,135, 60, RED);
      tft.drawRect(BUTTON2_X_MIN,BUTTON2_Y_MIN,135,60,WHITE);
      tft.setTextColor(WHITE);
      tft.setTextSize(3);
      tft.setCursor(235,95);
      tft.print(CHOICE2);

      tft.fillRect(BUTTON3_X_MIN,BUTTON3_Y_MIN,135, 60, RED);
      tft.drawRect(BUTTON3_X_MIN,BUTTON3_Y_MIN,135,60,WHITE);
      tft.setTextColor(WHITE);
      tft.setTextSize(3);
      tft.setCursor(70,175);
      tft.print(CHOICE3);

      tft.fillRect(BUTTON4_X_MIN,BUTTON4_Y_MIN,135, 60, RED);
      tft.drawRect(BUTTON4_X_MIN,BUTTON4_Y_MIN,135,60,WHITE);
      tft.setTextColor(WHITE);
      tft.setTextSize(3);
      tft.setCursor(235,175);
      tft.print(CHOICE4);
}
