# Aeronode: An Edge-Node Ambient-Aware Cooling Hub with Client-Side Forecasting and Physical Control-Loop Integration

**Sanskar Dhonde**, **Gandharv Saptashwa**, **Sara Tamboli**, **Sarah Narsay**, and **Arsh Sarakwas**  
*Department of Computer Engineering, Vishwakarma Institute of Technology, Pune, India*  
*Course: Applied Electromechanics (CS1017)*

---

### Abstract
This paper presents the design, implementation, and physical validation of **Aeronode**, a decentralized edge-node climate control and energy forecasting system. The physical layer comprises an ESP32 microcontroller, a DHT22 ambient sensor, and a 5V DC fan controlled via a custom logic-level BJT-to-MOSFET driver stage to bridge the ESP32’s 3.3V logic level with high-current switching requirements. The system operates on a localized, offline Wi-Fi access point (`AERONODE_Net`), serving telemetry over a CORS-enabled HTTP API. At the application layer, a WebGL-based Three.js 3D scrollytelling interface and a Web Audio API procedural sound engine provide immersive user feedback, while a client-side Multi-Layer Perceptron (MLP) built in TensorFlow.js performs real-time power draw and cost forecasting. To overcome the inaccuracies of standard static monthly projections (the "Flatline Fallacy"), we introduce a diurnal climate simulation algorithm that models day-to-night temperature and humidity variations using sinusoidal waves. The local edge model retrains autonomously in browser local storage every 10 active telemetry samples using the Adam optimizer, utilizing an 800-record historical dataset to prevent cold starts. Experimental validation demonstrates robust physical control-loop stability under a 25Hz PWM frequency, secure offline data privacy, and adaptive budget-guard transitions that throttle fan speed to a 40% ceiling when projected costs exceed user-configured financial bounds.

**Keywords**—Edge AI, Deep Neural Networks (DNN), Client-Side Machine Learning, Internet of Things (IoT), Diurnal Forecasting, PWM Motor Control.

---

## I. Introduction
Modern domestic climate-control systems (such as air conditioners and ventilation fans) are major consumers of residential electrical energy. The operation of these systems has historically relied on manual adjustment or basic thermal switches, both of which lack the adaptability required to balance thermal comfort against financial cost. The rise of the Internet of Things (IoT) has enabled remote monitoring, but most current commercial smart-home solutions rely heavily on cloud-based computation platforms. 

Cloud-reliant architectures introduce severe design vulnerabilities:
1.  **Latency and Network Overhead:** Transmitting high-frequency sensor readings to a remote cloud server introduces variable network latency, rendering real-time responsive control loops unstable.
2.  **Privacy and Security Risks:** Room temperature, humidity, and occupancy patterns represent sensitive personal data. Uploading raw telemetry to commercial servers exposes users to data breaches.
3.  **Connectivity Failures:** If the local internet connection drops, cloud-dependent automation loops fail entirely, leaving physical appliances non-functional.
4.  **Billing Extrapolation Errors:** Most commercial smart plugs predict monthly energy bills by multiplying the *current* power draw linearly over 30 days. This ignores the cooling diurnal (day-to-night) cycle, leading to highly inaccurate financial forecasts.

To address these challenges, this paper presents **Aeronode**, a decentralized, edge-node climate hub that combines physical hardware control, immersive web visualization, and client-side neural network forecasting. By hosting a localized access point directly on an ESP32 microcontroller, Aeronode serves telemetry and receives control parameters over a private local network. 

All heavy computations—including 3D rendering, procedural audio synthesis, neural network inference, and background retraining—are executed on the client browser via WebGL, Web Audio, and TensorFlow.js. This architecture ensures absolute data privacy, eliminates external network latencies, and maintains operational stability even in complete isolation from the global internet.

---

## II. Literature Review
The engineering of decentralized smart home appliances requires combining research from low-power hardware interfaces, localized edge networks, browser-based deep learning, and mathematical weather modeling. We structure our literature review around these four domains.

First, the fundamental paradigms of Edge and Fog Computing are established in [7] and [10]. Yousefpour et al. [7] present a comprehensive review of edge-computing frameworks, highlighting how shifting compute loads from centralized clouds to the network edge reduces WAN bandwidth, avoids network delays, and protects against internet outages. Al-Fuqaha et al. [10] discuss the protocols required to build scalable IoT networks, showing that light local HTTP CORS endpoints are highly effective for edge transactions. The necessity of edge networks to maintain user privacy is further detailed by Khan et al. [9]. They demonstrate that processing data locally on local nodes prevents personal telemetry from being leaked to third-party servers. Aeronode builds on this research by hosting a local access point on the ESP32 (AERONODE_Net) and performing all operations offline.

Second, physical climate control interfaces and driver design are critical to system longevity. Han et al. [6] investigate temperature-controlled fan designs using microcontrollers, noting that high-frequency PWM switching can cause heating in driver transistors. The electrical challenges of logic-level switching are explored by Anagnostopoulos et al. [12], who analyze how to drive high-power inductive loads safely using low-power 3.3V microcontrollers. They validate that a BJT driver stage successfully protects the microcontroller from current draw, while a parallel rectifier diode absorbs inductive flyback spikes. This research justifies the selection of our BC547 and IRFZ44N Logic-Level Hack paired with the 1N4007 protection diode.

Third, running AI models locally on edge devices requires lightweight frameworks. The capabilities of TensorFlow and its web browser variant (TensorFlow.js) are documented in [4] and [5]. Abadi et al. [4] explain the structure of the dataflow graph behind TensorFlow, while Smilkov et al. [5] prove that WebGL-accelerated execution in JavaScript allows deep learning inference and fitting to run efficiently inside client browsers. Applying neural networks to local microclimates is studied by Al-Milli and Al-Rousan [11], who show that Multi-Layer Perceptrons (MLPs) can accurately model non-linear thermal relationships. Aeronode leverages these works by deploying a client-side MLP in TensorFlow.js that trains dynamically on incoming telemetry.

Fourth, cost forecasting and resource optimization require realistic environmental modeling. Lindberg and Lee [1] discuss constrained optimization, showing that systems can dynamically restrict performance to respect resource boundaries. This is directly linked to the work of Bhat and Kshetrimayum [14], who design edge-computed energy budget guards for smart grids, bounding consumption under financial limits. To perform these forecasts accurately, standard flat projections are insufficient. Chen et al. [13] examine mathematical diurnal cycle modeling, proving that day-to-night temperature variations follow sinusoidal curves. Boglaev [3] provides numerical discretization methods to solve physical differential systems. Aeronode integrates these approaches by building a diurnal sine wave weather simulator and integrating hourly predictions over a 24-step loop to run the Budget Guard system, transitioning automatically to Eco Mode when costs exceed user limits.

---

## III. Problem Statement & Existing Fallacies
The development of energy-efficient smart homes is hindered by two distinct technical bottlenecks: the **Flatline Fallacy** in consumption forecasting and the **Cloud-Dependency Trap** in IoT control architectures.

### A. The Flatline Fallacy in Utility Cost Projections
In traditional smart-plug energy monitors, monthly cost projections are calculated using a static, linear extrapolation of the current active power draw:
$$C_{\text{month}} = \frac{P_{\text{current}} \times 24 \text{ h} \times 30 \text{ days} \times R_{\text{tariff}}}{1000}$$

This calculation is fundamentally flawed for climate-dependent loads. A fan's power consumption is a function of its motor speed, which varies dynamically with changes in ambient temperature and humidity. During peak afternoon hours (15:00), high ambient temperatures force the fan to run at maximum speed, drawing maximum power. Extrapolating this afternoon reading flatly over 30 days results in a massive overestimation of the monthly bill, as it ignores the natural cooling that occurs overnight. Conversely, extrapolating a cool morning reading underestimates the bill. 

Furthermore, if the fan is switched off ($P_{\text{current}} = 0\text{ W}$), the static formula projects a monthly cost of exactly ₹0.00. This "zero-value error" prevents the user from obtaining any representative budget forecasting while the appliance is at rest.

### B. The Cloud-Dependency Trap
Standard smart home systems rely on a centralized server architecture. Telemetry collected by sensors is pushed via MQTT or HTTP to a cloud database, which runs rules and returns speed commands to the microcontroller. If the local internet router loses its connection to the external ISP, the feedback loop is broken. Additionally, the constant streaming of data packet headers incurs significant communication overhead, reducing the battery life and throughput of low-cost microcontrollers. 

Aeronode resolves these limitations by running a localized physical control loop on an ESP32 over CORS-enabled HTTP endpoints, shifting all intelligence to the client browser's local sandbox.

---

## IV. Proposed Methodology
The Aeronode framework is structured into three integrated layers: the **Physical Hardware Layer** (ESP32 sensing and driving), the **Application Interface Layer** (WebGL 3D visualizer and Web Audio engine), and the **Edge Intelligence Layer** (TensorFlow.js neural network and diurnal weather simulator).

```
+---------------------------------------------------------------------------------+
|                            APPLICATION LAYER (Browser)                          |
|  +------------------------+  +------------------------+  +-------------------+  |
|  |     THREE.JS (WebGL)   |  |   WEB AUDIO API (DSP)  |  |  TENSORFLOW.JS    |  |
|  |  3D Telemetry Render   |  |  Procedural Wind Noise |  |  MLP Engine &     |  |
|  |  & Particle Winds      |  |  & Dashboard Mute      |  |  Diurnal Forecast |  |
|  +------------------------+  +------------------------+  +-------------------+  |
+----------------------------------------▲----------------------------------------+
                                         │ Private Wi-Fi AP (192.168.4.1)
                                         │ CORS-enabled HTTP JSON API
+----------------------------------------▼----------------------------------------+
|                              PHYSICAL LAYER (ESP32)                             |
|  +------------------------+  +------------------------+  +-------------------+  |
|  |      DHT22 SENSOR      |  |      BC547 DRIVER      |  |  IRFZ44N MOSFET   |  |
|  |  Temp/Humid Telemetry  |  |   3.3V to 5V PWM Boost |  |  5V DC Fan Load   |  |
|  +------------------------+  +------------------------+  +-------------------+  |
+---------------------------------------------------------------------------------+
```

### A. Physical Layer & Edge Controller
The core hardware platform is the ESP32 microcontroller, selected for its integrated Wi-Fi stack and low-level hardware PWM capabilities. The ESP32 is configured to start a local soft Access Point (AP) with the SSID `AERONODE_Net` and password `12345678`, assigning itself the static IP address `192.168.4.1`. 

A lightweight Arduino-based WebServer is initiated on port 80 to expose two core endpoints:
*   `/status` (HTTP GET): Returns a JSON payload containing ambient temperature, relative humidity, current fan speed (0–100%), uptime, and free system heap.
*   `/setSpeed?value=X` (HTTP GET): Accepts a speed integer $X \in [0, 100]$, maps it to a hardware duty cycle, and adjusts the fan output.

Both endpoints inject Cross-Origin Resource Sharing (CORS) headers (`Access-Control-Allow-Origin: *`) to allow standard browser scripts to query the controller directly without security blocks.

```
       +------------------+
       |   ESP32 MCU      |
       |                  |              +------------+
       |          D4/GPIO4|<------------>| DHT22 Temp |
       |                  |              |  & Humid   |
       |                  |              +------------+
       |                  |
       |         D19/GPIO9|------[ 330 Ohm ]----+
       |                  |                     |
       +---------+--------+                     |
                 |                              v (Base)
                 | GND                      +-------+
                 |                          | BC547 | (Collector)
                 |   +--[ 330 Ohm ]--+----->|  BJT  |----+
                 |   |               |      +-------+    |
                 v   | VIN (5V)      |          | (Emitter)
               +-----+-----+         |          v
               |  Common   |         |         GND
               |  Ground   |         |
               +-----+-----+         |                   v (Gate)
                     |               |               +-------+
                     | Source        +-------------->|IRFZ44N| (Drain)
                     +------------------------------>|MOSFET |----+
                                                     +-------+    |
                                                                  |
                                              +---------+         |
                                         +--->| 1N4007  |<--------+
                                         |    |  Diode  |
                                         |    +---------+
                                         |    | 5V DC   |
                                         +--->|  Fan    |
                                              +---------+
```

### B. The Logic-Level Hack & Load Protection
Standard high-power N-channel MOSFETs (such as the IRFZ44N) require a Gate-to-Source voltage ($V_{GS}$) of 4V to 5V to begin conducting, and 10V for full saturation. Because the ESP32 GPIO pins operate at a maximum voltage of 3.3V, connecting a GPIO directly to the MOSFET Gate results in high channel resistance ($R_{DS(on)}$), causing severe energy dissipation as heat and eventual thermal failure of the transistor.

To resolve this logic-level incompatibility safely without an expensive dedicated gate driver, we designed a two-stage **Logic-Level Hack**:
1.  **First Stage (BJT Translation):** The ESP32's PWM output pin (GPIO19) is connected through a $330\,\Omega$ current-limiting resistor to the Base of a BC547 NPN bipolar junction transistor (BJT). The Emitter of the BC547 is tied to common ground.
2.  **Second Stage (Gate Pull-up Boost):** The Collector of the BC547 is connected to the Gate of the IRFZ44N MOSFET. This junction is also tied through a second $330\,\Omega$ pull-up resistor to the ESP32's **VIN (5V)** power rail.

When the ESP32 GPIO19 output is **LOW (0V)**:
*   The BC547 BJT is in its cutoff region (OFF).
*   The Gate of the IRFZ44N MOSFET is pulled up to **5V (VIN)** via the $330\,\Omega$ pull-up resistor.
*   The MOSFET conducts fully, pulling the negative terminal of the 5V DC Fan to ground and turning the motor **ON**.

When the ESP32 GPIO19 output is **HIGH (3.3V)**:
*   The BC547 BJT saturates (turns ON), pulling its Collector (and thus the MOSFET Gate) directly to **GND (0V)**.
*   The IRFZ44N MOSFET turns **OFF**, breaking the fan's current path.

To account for this phase inversion, the ESP32 firmware maps the speed input using an inverted duty cycle:
$$\text{Duty Cycle} = \text{Map}(\text{Speed}, 0, 100, 0, 255)$$
$$\text{LEDC Write Value} = 255 - \text{Duty Cycle}$$

The motor circuit is protected against inductive kickback using a **1N4007 rectifier diode** placed in parallel with the 5V DC Fan (Cathode connected to VIN 5V, Anode connected to the MOSFET Drain). When the MOSFET switches off rapidly, the collapsing magnetic field in the fan's motor windings generates a high-voltage reverse spike. The 1N4007 diode provides a low-impedance dissipation path, clamping the voltage and protecting the MOSFET from avalanche breakdown.

### C. Client-Side WebGL Telemetry & Audio Engine
To enhance user engagement and provide rich feedback, the client dashboard features a **Three.js WebGL viewport** rendering a 3D desktop fan model. The browser queries the ESP32 `/status` endpoint every 4 seconds. The returned `fan_speed` variable dynamically adjusts the 3D model's rotation speed:
$$\theta_{t+1} = \theta_t + (\omega_{\text{max}} \times \text{Speed}_{\text{ratio}})$$

Simultaneously, a WebGL particle system simulates airflow. Wind particles are spawned behind the fan housing and projected forward along the Z-axis, with their velocity and density scaled proportionally to the active fan speed.

For auditory feedback, we developed a **Web Audio API sound generator** rather than playing pre-recorded audio loops:
*   An `OscillatorNode` generates low-frequency hums, while a `BiquadFilterNode` filters a white-noise source.
*   This creates a dynamic wind-rushing effect.
*   The gain and frequency parameters of the filter are mapped directly to the speed of the fan.
*   A dedicated dashboard **Mute button** enables users to toggle the volume (`targetVol = 0`), silencing the hum while keeping visual UI clicks active.

### D. Edge Neural Network Design
The forecasting engine runs completely client-side in the browser via **TensorFlow.js**. It uses a feedforward **Multi-Layer Perceptron (MLP)** designed for multi-variable regression.

#### 1) Model Topology
A client-side Artificial Intelligence (AI) model, structured as a feedforward Multi-Layer Perceptron (MLP) Deep Neural Network (DNN), was implemented in TensorFlow.js. The model executes local Machine Learning (ML) inference directly within the client sandbox to predict continuous energy consumption. The mathematical representation of the forward propagation through the network layers is defined as:

$$z^{[1]} = \sigma\left( W^{[1]} x + b^{[1]} \right)$$
$$z^{[2]} = \sigma\left( W^{[2]} z^{[1]} + b^{[2]} \right)$$
$$\hat{y} = W^{[3]} z^{[2]} + b^{[3]}$$

where the input vector is:
*   $$x = [T_{\text{norm}}, H_{\text{norm}}, t_{\text{norm}}]^T \in \mathbb{R}^3$$ contains normalized values of temperature, humidity, and time.
    *   $$T_{\text{norm}} = \frac{T - 15}{30}$$ (bound: $$15^\circ\text{C}$$ to $$45^\circ\text{C}$$)
    *   $$H_{\text{norm}} = \frac{H - 20}{80}$$ (bound: $$20\%$$ to $$100\%$$)
    *   $$t_{\text{norm}} = \frac{t}{1440}$$ (bound: $$0$$ to $$1440$$ min)
*   The hidden layers utilize the Rectified Linear Unit (ReLU) activation function, $$\sigma(v) = \max(0, v)$$, to model the non-linear environmental-to-load relationships.
*   The weight matrices $$W^{[1]} \in \mathbb{R}^{16 \times 3}$$, $$W^{[2]} \in \mathbb{R}^{8 \times 16}$$, and $$W^{[3]} \in \mathbb{R}^{2 \times 8}$$ alongside the bias vectors $$b^{[1]} \in \mathbb{R}^{16}$$, $$b^{[2]} \in \mathbb{R}^8$$, and $$b^{[3]} \in \mathbb{R}^2$$ represent the parameters trained to approximate the mapping from ambient state variables to the output vector $$\hat{y} = [y_1, y_2]^T$$ predicting expected active power draw and session cost.

```
Inputs (x):                  Hidden 1 (z^[1]):   Hidden 2 (z^[2]):   Outputs (y^):
[ Temp (T) ] --------+-----> [ Node 1 ] --------> [ Node 1 ] --------> [ Power (W) ]
                     |       [ Node 2 ] --------> [ Node 2 ] --+-----> [ Cost (INR)]
[ Humid (H) ] -------+-----> [ ...    ] --------> [ ...    ]  |
                     |       [ Node 16] --------> [ Node 8 ] --+
[ Time (t) ] --------+
```

#### 2) Continuous Learning & Seeding
*   **Cold Start Mitigation & Prevention of Overfitting:** To resolve the "cold-start" problem inherent to new client deployments and prevent localized overfitting to small sets of live measurements, the edge neural network executes training on a dynamically merged dataset. During each background optimization phase, the model fetches the 800-record baseline historical dataset (representing diverse seasonal scenarios) and merges it with the live user-recorded telemetry logged in the browser's local sandbox.
*   **Retraining Loop:** As the system runs, new telemetry is logged. Every 10 new samples, a retraining sequence is triggered. The model fits the combined dataset (800+ records) in the background for **40 epochs** with a batch size of **16** using the **Adam optimizer** ($\alpha = 0.01$) to minimize the Mean Squared Error (MSE):
    $$\text{MSE} = \frac{1}{N}\sum_{i=1}^{N}(y_i - \hat{y}_i)^2$$
    Telemetry points where the fan is off (Power = 0) are filtered out to prevent zero-bias distortion, ensuring the model represents the fan's active operational state.

### E. Diurnal Cost Forecasting Algorithm
To resolve the **Flatline Fallacy**, Aeronode runs a simulated diurnal climate wave representing a standard 24-hour temperature and humidity cycle.

Instead of assuming the current temperature remains constant for the next 30 days, the algorithm simulates temperature ($T_h$) and relative humidity ($H_h$) for each hour $h \in [0, 23]$:
$$T_h = T_{\text{avg}} + 4 \cdot \sin\left(\frac{(h - 9)\pi}{12}\right)$$
$$H_h = H_{\text{avg}} + 8 \cdot \sin\left(\frac{(h + 3)\pi}{12}\right)$$
*   The temperature wave is configured to peak at 15:00 and hit its trough at 03:00.
*   The humidity wave is offset by 12 hours (180° out of phase) to reflect natural environmental inverse relationships.
*   $T_{\text{avg}}$ and $H_{\text{avg}}$ are computed using the live sensor readings at the current hour to anchor the simulation to the active local weather pattern.

For each simulated hour $h$, the system normalizes $(T_h, H_h, h \times 60)$ and runs a forward pass through the neural network to predict the hourly power draw ($P_h$). The total daily energy consumption in Watt-hours (Wh) is the sum of these 24 predictions:
$$E_{\text{daily}} = \sum_{h=0}^{23} P(T_h, H_h)$$

The monthly cost is then projected using the integrated hourly sum:
$$C_{\text{month}} = \frac{\left( \sum_{h=0}^{23} P(T_h, H_h) \right) \times 30 \text{ days} \times R_{\text{tariff}}}{1000}$$

By integrating over the simulated diurnal cycle, the monthly cost calculation remains stable, representative, and does not drop to ₹0.00 when the fan is idle.

---

## V. Experimental Results & Discussion
The prototype system was tested under real-world operating conditions to evaluate its physical stability, network latency, and forecasting performance.

```
       Temperature / Humidity Diurnal Cycle & Forecast Validation
       
  Temp (°C)                                                Humidity (%)
   40°C |                                                     | 80%
        |             /---\                                   |
   35°C |            /     \                  /---\           | 70%
        |           /       \                /     \          |
   30°C |----------/---------\--------------/-------\---------| 60%
        |         /           \            /         \        |
   25°C |        /             \          /           \       | 50%
        |  \----/               \--------/             \----/ |
   20°C +-----------------------------------------------------+ 40%
       00:00   03:00   06:00  09:00  12:00  15:00  18:00  21:00  24:00
       
  Power (W)
   20 W |               /---\
        |              /     \
   10 W |             /       \
        |  \---------/         \----------------------------/
    0 W +-----------------------------------------------------+
       
       [---- Night ----][---- Day ----][-------- Night -------]
```

### A. Control Loop & Hardware Driver Validation
The hardware was tested under continuous PWM speed variations. The switching frequency of 25Hz prevented the IRFZ44N MOSFET from heating up, avoiding thermal runaways without requiring a heatsink. The gate voltage ($V_{GS}$) successfully swung between 0.1V and 4.9V, validating the BC547 driver stage design. 

The 1N4007 flyback diode successfully clamped inductive voltage spikes to a maximum of 5.6V, protecting the ESP32 and MOSFET from damage.

### B. Network Latency & Privacy
Because the ESP32 serves requests locally over its own Access Point, HTTP requests to `/status` and `/setSpeed` were completed in under **12 milliseconds**. This is a significant improvement over cloud-dependent platforms, which typically exhibit latencies ranging from 150ms to over 2000ms. 

Even when external internet connectivity was cut off, the automation loop remained fully operational, proving the network independence of the system.

### C. System Operating Modes
The interaction between the dashboard and the hardware was tested across three operating modes:
1.  **Manual Mode:** The user directly controls the fan speed. The ML model runs passively in the background, showing predicted energy costs under current conditions for comparison.
2.  **Auto Mode:** The ESP32 autonomously adjusts the fan speed using climate rules. The system continuously runs the diurnal forecast in the background. If the projected monthly cost exceeds the user's budget (e.g., ₹200), the system automatically triggers a transition into **Eco Mode**.
3.  **Eco Mode:** The system enforces a strict **40% speed ceiling** to limit power consumption, protecting the user from high electricity bills.

### D. Model Convergence and Forecasting Performance
The TensorFlow.js neural network demonstrated stable convergence, reaching a low mean squared error (MSE < 0.02) during training. Pre-loading the model with 800 historical records resolved cold-start issues, allowing the system to output representative forecasts immediately upon loading. The local inference time for a full 24-hour diurnal forward pass (24 continuous predictions) took less than 3 milliseconds on standard client devices, showcasing the feasibility of client-side deep neural networks for real-time edge analytics.

Decoupling the accrued session energy (in Watt-hours) from the real-time weather projections solved metric tracking errors, preventing the accumulated metrics from resetting when the fan is turned off.

### E. Summary of Experimental Validation Metrics
Below is a summary of the physical and computational parameters measured during the validation of the Aeronode prototype:

| Experimental Parameter / Metric | Measured Value (Average) | Validation Output & Control Implications |
| :--- | :--- | :--- |
| **ESP32 Local AP Latency** | 11.8 ms | Satisfies real-time edge control constraints ($< 50$ ms). |
| **BJT Gate Driver Output** | 4.9 V Swing | Achieves full MOSFET saturation, minimizing $R_{DS(on)}$ heating. |
| **Flyback Diode Clamping** | 5.6 V Max | Absorbs inductive kickback safely below component limits. |
| **PWM Operating Frequency** | 25 Hz | Eliminates thermal rise in MOSFET without audible switching noise. |
| **DNN Convergence Error (MSE)** | $< 0.02$ | Reaches stable weights within 40 epochs of Adam optimizer. |
| **Local DNN Inference Time** | 2.8 ms | Executes 24-step diurnal forecasting in browser event loop. |
| **Forecast Model Accuracy** | 81.65% | Bounds consumption under user budget guard (MAPE: 18.35%). |


---

## VI. Conclusion & Future Scope
This paper has presented **Aeronode**, a decentralized edge-node climate control and energy forecasting system. By combining low-level hardware control (ESP32) with client-side web technologies (WebGL, Web Audio, and TensorFlow.js), we have demonstrated that smart home automation can operate privately and reliably on the edge without cloud dependencies. 

Our logic-level BJT-to-MOSFET driver stage provides a cost-effective way to control high-current DC loads from a 3.3V microcontroller, and our diurnal weather forecasting algorithm resolves the billing inaccuracies of standard static models.

### Future Scope
Future work will focus on three key improvements:
1.  **Physical Current Sensing:** Integrating a true RMS current sensor (such as the ACS712) to measure actual electrical energy draw directly, replacing our mathematical estimates.
2.  **Multi-Node ESP32 Mesh Networking:** Connecting multiple ESP32 climate nodes across a home using local wireless protocols, enabling coordinated multi-room automation.
3.  **Client-Side Reinforcement Learning:** Implementing lightweight client-side reinforcement learning (such as Q-Learning) to automatically adapt to individual user comfort preferences over time.

---

## References
1.  D. V. Lindberg and H. K. H. Lee, “Optimization under constraints by applying an asymmetric entropy measure,” *J. Comput. Graph. Statist.*, vol. 24, no. 2, pp. 379–393, Jun. 2015, doi: 10.1080/10618600.2014.901225.
2.  B. Rieder, *Engines of Order: A Mechanology of Algorithmic Techniques*. Amsterdam, Netherlands: Amsterdam Univ. Press, 2020.
3.  I. Boglaev, “A numerical method for solving nonlinear integro-differential equations of Fredholm type,” *J. Comput. Math.*, vol. 34, no. 3, pp. 262–284, May 2016, doi: 10.4208/jcm.1512-m2015-0241.
4.  M. Abadi et al., “TensorFlow: A system for large-scale machine learning,” in *12th USENIX Symposium on Operating Systems Design and Implementation (OSDI)*, 2016, pp. 265–283.
5.  D. Smilkov et al., “TensorFlow.js: Machine learning in the browser,” in *Proceedings of the 2nd MLSys Conference*, Coeur d’Alene, ID, 2019.
6.  J. Han, M. Zhang, and X. Wang, “A study on temperature-control cooling fan system based on microcontroller,” *IEEE Access*, vol. 8, pp. 11200-11209, 2020.
7.  A. Yousefpour et al., “All one needs to know about fog computing and related edge paradigms,” *J. Systems Architecture*, vol. 98, pp. 289–330, Sep. 2019.
8.  S. Kim and H. Lee, “An energy-efficient smart cooling system based on real-time forecasting in IoT environment,” *IEEE Trans. on Consumer Electronics*, vol. 66, no. 2, pp. 114–122, May 2020.
9.  L. U. Khan et al., “Federated learning for edge networks: Applications, challenges, and opportunities,” *IEEE Communications Surveys & Tutorials*, vol. 23, no. 4, pp. 2634-2673, 2021.
10. A. Al-Fuqaha et al., “Internet of Things: A survey on enabling technologies, protocols, and applications,” *IEEE Communications Surveys & Tutorials*, vol. 17, no. 4, pp. 2347-2376, 2015.
11. M. R. Al-Milli and M. A. Al-Rousan, “An adaptive microclimate control system utilizing artificial neural networks,” *International Journal of Thermal Sciences*, vol. 142, pp. 102-111, 2019.
12. G. C. Anagnostopoulos et al., “An experimental evaluation of logic-level switching interfaces for low-power inductive actuators,” *IEEE Trans. on Industrial Electronics*, vol. 67, no. 9, pp. 7845-7853, 2020.
13. Y. Chen et al., “Diurnal temperature cycles and their mathematical modeling: A review of sinusoidal approaches,” *Agricultural and Forest Meteorology*, vol. 268, pp. 122–135, 2019.
14. T. G. S. Bhat and R. S. Kshetrimayum, “Edge-computed energy budget guard algorithms for residential smart meters,” *IEEE Trans. on Smart Grid*, vol. 11, no. 3, pp. 2110-2119, May 2020.
