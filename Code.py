#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
const char* ssid = "Kris Yeung";
const char* password = "12345678";
ESP8266WebServer server(80);
String currentPrice = "5.00";
String currentProduct = "Apple";
const char* htmlPage = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta charset="UTF-8">
    <title>Electronic Price Tag Control</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 500px;
            margin: 0 auto;
            padding: 20px;
            background: #f0f0f0;
        }
        .container {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        label {
            display: block;
            margin: 15px 0 5px;
            color: #555;
            font-weight: bold;
        }
        input {
            width: 100%;
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
        }
        button {
            width: 100%;
            padding: 12px;
            margin-top: 20px;
            background: #4CAF50;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 18px;
            cursor: pointer;
        }
        button:hover {
            background: #45a049;
        }
        .preview {
            margin-top: 20px;
            padding: 10px;
            background: #f9f9f9;
            border-radius: 5px;
            text-align: center;
        }
        .price-display {
            font-size: 24px;
            color: #4CAF50;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Electronic Price Tag Control</h1>
        <form action="/update" method="GET">
            <label>Product Name:</label>
            <input type="text" name="product" placeholder="e.g., Coffee" required>
            
            <label>Price (USD):</label>
            <input type="text" name="price" placeholder="e.g., 25.00" required>
            
            <button type="submit">Update Price Tag</button>
        </form>
        <div class="preview">
            <div>Currently Displaying:</div>
            <div class="price-display" id="currentInfo">Loading...</div>
        </div>
    </div>
    <script>
        function updatePreview() {
            fetch('/status')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('currentInfo').innerHTML = 
                        data.product + '<br>$' + data.price;
                });
        }
        updatePreview();
        setInterval(updatePreview, 2000);
    </script>
</body>
</html>
)rawliteral";
void setup() {
  Serial.begin(115200);
  Serial.println("Initializing OLED...");
  if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("Address 0x3C failed, trying 0x3D");
    if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3D)) {
      Serial.println("OLED initialization failed, please check connection");
      for(;;);
    }
  }
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("OLED Ready!");
  display.display();
  delay(2000);
  connectToWiFi();
  server.on("/", handleRoot);
  server.on("/update", handleUpdate);
  server.on("/status", handleStatus);
  server.begin();
  Serial.print("http://");
  Serial.println(WiFi.localIP());
  updateDisplay();
}
void loop() {
  server.handleClient();
}
void connectToWiFi() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.println("Connecting to WiFi");
  display.println(ssid);
  display.display();
  WiFi.begin(ssid, password);
  int attempts = 0;
  while(WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  if(WiFi.status() == WL_CONNECTED) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("WiFi Connected!");
    display.print("IP: ");
    display.println(WiFi.localIP());
    display.display();
    delay(2000);
    Serial.println("");
    Serial.print("WiFi connected, IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("WiFi Failed!");
    display.println("Check password");
    display.display();
    Serial.println("WiFi connection failed");
  }
}
void handleRoot() {
  server.send(200, "text/html", htmlPage);
}
void handleUpdate() {
  if(server.hasArg("product") && server.hasArg("price")) {
    currentProduct = server.arg("product");
    currentPrice = server.arg("price");
    updateDisplay();
    String message = "Updated!\nProduct: " + currentProduct + "\nPrice: $" + currentPrice;
    server.send(200, "text/plain", message);
    Serial.println("Price updated: " + currentProduct + " - $" + currentPrice);
  } else {
    server.send(400, "text/plain", "Missing parameters");
  }
}
void handleStatus() {
  String json = "{\"product\":\"" + currentProduct + "\",\"price\":\"" + currentPrice + "\"}";
  server.send(200, "application/json", json);
}
void updateDisplay() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.println(currentProduct);
  display.setTextSize(3);
  display.setCursor(0, 30);
  display.print("$");
  display.setTextSize(3);
  display.setCursor(20, 28);
  display.println(currentPrice);
  display.display();
}
