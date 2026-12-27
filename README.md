🛰️ LEO SatCom MQTT Simulator
A simulation project exploring how MQTT messages behave over a Low Earth Orbit (LEO) satellite communication link. It models link conditions such as latency and intermittent connectivity between IoT devices and a ground station.

🚀 Live Simulation
Add your simulator link here:
https://wokwi.com/projects/484488996114173953

📌 Project Overview
This project combines MQTT messaging with a simulated satellite communication link. It helps demonstrate how changing network conditions can affect message delivery between IoT devices and a ground station.

🎯 Objectives
- Understand MQTT communication between devices and a ground station
- Simulate latency in a satellite communication link
- Observe message delivery during intermittent connectivity
- Explore communication challenges in LEO satellite IoT systems
- 
🛠️ Technologies Used
- MQTT
- [Programming language]
- [MQTT broker or simulator]
- [Other tools or libraries]
  
⚙️ Key Features
- MQTT publisher and subscriber
- Simulated LEO satellite link
- Configurable message delay
- Intermittent connection behavior
- Message and connection status logging
  
🏗️ System Architecture
IoT Device
    |
 MQTT Publisher
    |
Simulated LEO Link
(latency / connection changes)
    |
 MQTT Broker
    |
Ground Station
Update the diagram to match how your implementation handles the broker and simulated link.

🔄 Working Principle
1. The IoT device publishes a message to an MQTT topic.
2. The simulator applies the configured satellite link conditions.
3. The MQTT subscriber at the ground station listens for messages.
4. The simulator records message delivery and connection status.
5. Results can be compared across different link scenarios.
▶️ How to Run
Add the actual setup and run commands for your project here:
# Example only — replace with your project's commands
pip install -r requirements.txt
python main.py
📊 Example Output
Replace this sample with output from an actual run:
[DEVICE] Message published
[LEO LINK] Simulated delay applied
[GROUND STATION] Message received

🧠 Concepts Demonstrated
- MQTT publish and subscribe
- IoT communication
- Satellite link simulation
- Network latency
- Intermittent connectivity
- Message delivery monitoring

🔮 Future Enhancements
- Simulate packet loss and limited bandwidth
- Add adjustable satellite pass or connection windows
- Measure message delivery time and success rate
- Export logs or simulation metrics
- Add a dashboard for viewing link behavior

📚 References
- MQTT.org
- [Add relevant LEO satellite communication reference]

👨‍💻 Author
Suru Vishal
Electronics and Communication Engineering student

⭐ If you find this project useful, consider starring the repository.
