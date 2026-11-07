# CASE STUDY
**Subject:** CS2302: Logic Design and Microprocessor (LDM)  
**Title:** Microcontroller-Driven PWM Motor Regulation, Inverted Digital Logic Switching, and Edge-AI Diurnal Power Forecasting  
**Topic/Domain/Area:** Digital Electronics & Microprocessor Peripherals – Transistor Logic Inversion, Hardware PWM Timers, Inductive Transient Clamping, and Microcontroller Edge-AI Integration  

| Student Name | Sanskar Dhonde |
| :--- | :--- |
| **Class** | S.Y. B.Tech (Computer Engineering, Div J) |
| **Roll Number** | 35 (PRN: 1251070158) |
| **Course Code** | CS2302 (Logic Design and Microprocessor) |
| **Submission Date** | 08/11/26 |
| **Teacher / Guide Name** | Prof. Anil Baban Kadu |

---

## 1. Case Background
Modern embedded computing and computer engineering require bridging low-level digital logic and microprocessor architectures with physical electromechanical peripherals and intelligent software systems. Under the **CS2302: Logic Design and Microprocessor** framework, modern computing extends beyond abstract simulation into practical hardware-software co-design—spanning transistor-level logic switching, memory-mapped I/O peripherals, hardware timer counters, and intelligent edge processing (aligned with **CS2302 Course Project Category 13: Microcontroller combined with Machine Learning & AI**).

In smart domestic and industrial ventilation systems, two fundamental hardware and architectural challenges arise:
1. **Digital Logic Level Mismatch & Inductive Switching Constraints:** Microprocessors and microcontrollers (such as the 3.3V ESP32 Harvard-architecture processor) operate on low-voltage logic (LVTTL). Their GPIO output stages cannot supply the current or the gate-threshold voltage ($V_{GS(\text{th})}$) required to drive power MOSFETs (like the IRFZ44N) into full saturation. Furthermore, rapid digital switching of inductive loads (DC fan motor windings) induces severe back-EMF voltage transients ($\mathcal{E} = -L \frac{di}{dt}$) that can destroy semiconductor junctions unless properly clamped.
2. **Static Forecasting Inaccuracies & Cloud Latency:** Conventional smart appliance architectures offload processing to remote cloud servers, incurring latency, communication overhead, and privacy risks. Moreover, their energy forecasting systems employ naive flatline linear extrapolation—assuming daytime peak temperatures persist indefinitely over a 30-day billing cycle. This distorts projected energy budgets and triggers erratic control actions.

To solve these problems, an engineering team designed **Aeronode**, an autonomous embedded edge-system. The physical layer features an ESP32 microcontroller executing hardware-timed Pulse Width Modulation (PWM) via internal counter registers at $f_{\text{sw}} = 25\text{ Hz}$. A discrete **BC547 NPN BJT logic inverter stage** shifts the 3.3V digital signal into a 0–5V gate drive for an IRFZ44N MOSFET, while a **1N4007 flyback diode** clamps inductive switching spikes. Rather than transmitting data to external servers, the microcontroller operates an offline local Soft Access Point (`AERONODE_Net`), serving environmental telemetry from a calibrated DHT22 sensor over an embedded HTTP server with zero-copy JSON buffers.

At the client application layer, an in-browser Deep Neural Network Multi-Layer Perceptron (MLP) built in TensorFlow.js performs real-time power regression. To eliminate the inaccuracies of static linear projections, the system integrates a mathematical **24-hour diurnal sinusoidal climate cycle** that models solar day-to-night temperature and humidity variations, enabling precise monthly cost estimation and driving an autonomous budget-guard throttle.

---

## 2. Problem Statement
*A study of microcontroller-based hardware PWM generation, discrete BJT digital logic inversion, and inductive transient clamping for electromechanical motor control, integrated with a client-side neural network and a 24-hour diurnal climate model to achieve autonomous electrical budget management without cloud dependence.*

---

## 3. Objectives (Mapped to CS2302 Course Outcomes)
1. **Explain Digital Logic Inversion & Level Shifting (CO1, CO2):** Analyze the operation of a discrete BC547 BJT inverter stage to shift 3.3V LVTTL logic to a 5V CMOS gate drive, constructing the truth table and deriving the inverted PWM relationship.
2. **Analyze Microprocessor Peripheral Architecture & Timers (CO4, CO5):** Examine the ESP32 LEDC timer-counter architecture, register configuration, and memory-mapped GPIO operations used to synthesize an 8-bit, 25 Hz hardware PWM waveform.
3. **Formulate Inductive Transient Suppression & Flyback Dynamics (CO1, CO3):** Model the back-EMF voltage transient ($\mathcal{E} = -L \frac{di}{dt}$) in motor inductive coils during MOSFET turn-off and evaluate the forward-clamping performance of an anti-parallel freewheeling diode.
4. **Evaluate Dynamic Switching vs. Conduction Dissipation (CO1, CO5):** Quantitatively compare the MOSFET thermal dissipation ($P_{\text{sw}}$ vs. $P_{\text{cond}}$) at low frequency (25 Hz) versus high frequency (25 kHz) to justify heatsink-free operation.
5. **Implement Edge-AI Diurnal Energy Modeling & Budget Guard Logic (CO2, CO6):** Model 24-hour diurnal sinusoidal temperature/humidity waves, compare projected monthly billing against static flatline extrapolation, and implement an autonomous budget-guard policy throttling fan speed to a 40% ceiling.

---

## 4. Case Details
The Aeronode hardware, firmware, and inference pipeline operates across six synchronized stages (Table 1).

### Table 1: Aeronode 6-Stage System Pipeline
| Stage | Subsystem | Hardware / Architectural Function | CS2302 Alignment |
| :---: | :--- | :--- | :--- |
| **1** | **Ambient Telemetry Sensing** | DHT22 digital capacitive sensor sampled via GPIO4 through a 10 kΩ pull-up bridge every 2.5 s. | Microprocessor Interfacing & Timed Polling |
| **2** | **Hardware PWM Synthesis** | ESP32 LEDC peripheral timer-counter configured for 8-bit resolution (0–255 counts) at 25 Hz. | Timer/Counter Architecture & Registers |
| **3** | **BJT Digital Logic Inversion** | BC547 NPN transistor acts as a hardware NOT gate, translating 3.3V logic to 0–5V gate levels. | Digital Logic, Inversion & Level Shifting (CO1) |
| **4** | **Power MOSFET & Flyback Clamping** | IRFZ44N switches 5V fan motor current at Drain; 1N4007 clamps inductive back-EMF spikes. | Output Actuation & Transient Protection |
| **5** | **Embedded SoftAP Web Server** | Internal HTTP server runs on Port 80 (`AERONODE_Net`), serving JSON telemetry from heap buffers. | Embedded Systems & Memory Management |
| **6** | **Edge-AI Diurnal Forecasting** | Client browser executes TensorFlow.js MLP regression, solves diurnal equations, and enforces budget guards. | Microcontroller & AI Integration (Project Item 13) |

```
                 +5V (Microcontroller VIN)
                     |
        +------------+------------+
        |                         |
        |                       [ + ]
      [330Ω]                     [FAN] 5V DC Motor (Inductive Load)
     Pull-Up                    [ - ]
        |                         |----+
        +---------+               |    |
        |         |               |  [ 1N4007 ] (Flyback Freewheeling Diode,
        |       |--- Gate         |    |         Cathode to +5V, Anode to Drain)
        |    ---| IRFZ44N         |----+
        |       |---> Source      |
     Collector    |               |
        |         +-------+-------+
     [BC547]              |
   Base --[330Ω]--+      GND
  Emitter         |
        |       GPIO18 (ESP32 LEDC PWM Output)
       GND
```
*Figure 1: Schematic of the Digital Inverter Bridge, IRFZ44N Power MOSFET, and 1N4007 Clamping Diode.*

---

## 5. Performance Example & Analytical Calculations

### 5.1 Digital Logic Inversion & Switching Loss Comparison
Consider a 5V DC ventilation fan rated at $P_{\text{rated}} = 2.0\text{ W}$, drawing a continuous current $I_D = 0.4\text{ A}$ (equivalent motor winding resistance $R_{\text{motor}} = 12.5\ \Omega$). 

The switching device is an **IRFZ44N N-channel Power MOSFET** ($R_{DS(\text{on})} \approx 0.028\ \Omega$ at $V_{GS} = 5\text{V}$, input capacitance $C_{\text{iss}} \approx 1700\text{ pF}$, gate charge $Q_g \approx 60\text{ nC}$). The gate charges through a collector pull-up resistor $R_{\text{pullup}} = 330\ \Omega$.

1. **Gate Charging Time Constant ($\tau$) and Rise/Fall Times:**
   $$\tau = R_{\text{pullup}} \times C_{\text{iss}} = 330\ \Omega \times (1.7 \times 10^{-9}\text{ F}) \approx 5.61 \times 10^{-7}\text{ s} = 561\text{ ns}$$
   The turn-on rise time ($10\%$ to $90\%$ of $V_{GS}$) is:
   $$t_r \approx 2.2 \times \tau \approx 2.2 \times 561\text{ ns} \approx 1.234\ \mu\text{s}$$
   The turn-off fall time through the saturated BC547 collector is:
   $$t_f \approx 0.100\ \mu\text{s}$$

2. **MOSFET Conduction Loss ($P_{\text{cond}}$):**
   At full 100% duty cycle, the static ohmic dissipation across the channel is:
   $$P_{\text{cond}} = I_D^2 \times R_{DS(\text{on})} = (0.4\text{ A})^2 \times 0.028\ \Omega = 0.00448\text{ W} = \mathbf{4.48\text{ mW}}$$

3. **Dynamic Switching Loss ($P_{\text{sw}}$) Analysis:**
   During switching transitions, the simultaneous presence of Drain voltage and Drain current generates energy loss per cycle:
   $$E_{\text{sw}} = \frac{1}{2} V_{DD} I_D (t_r + t_f) = \frac{1}{2}(5\text{ V})(0.4\text{ A})(1.234\ \mu\text{s} + 0.100\ \mu\text{s}) = 1.334\ \mu\text{J}$$

### Table 2: Loss Analysis: Low-Frequency PWM (25 Hz) vs. Standard High-Frequency PWM (25 kHz)
| Operational Metric | 25 Hz PWM (Aeronode Architecture) | 25 kHz PWM (Conventional High-Frequency) | Engineering Significance |
| :--- | :--- | :--- | :--- |
| **Switching Frequency ($f_{\text{sw}}$)** | $25\text{ Hz}$ | $25{,}000\text{ Hz}$ | 1000× frequency difference |
| **Switching Loss ($P_{\text{sw}} = f_{\text{sw}} E_{\text{sw}}$)** | $25 \times 1.334\ \mu\text{J} = \mathbf{0.0334\text{ mW}}$ | $25{,}000 \times 1.334\ \mu\text{J} = \mathbf{33.35\text{ mW}}$ | **1000× lower switching loss** |
| **Conduction Loss ($P_{\text{cond}}$)** | $4.48\text{ mW}$ | $4.48\text{ mW}$ | Independent of frequency |
| **Total Transistor Dissipation ($P_{\text{total}}$)** | $\mathbf{4.51\text{ mW}}$ | $\mathbf{37.83\text{ mW}}$ | 8.4× lower overall dissipation |
| **Switching-to-Conduction Ratio** | $P_{\text{sw}} / P_{\text{cond}} = \mathbf{0.75\%}$ | $P_{\text{sw}} / P_{\text{cond}} = \mathbf{744.4\%}$ | Dominates thermal budget at high frequency |
| **Thermal Management** | **No heatsink required** ($T_J \approx T_{\text{ambient}}$) | Aluminum heatsink required | Compact footprint and reduced BOM cost |

---

### 5.2 Diurnal Weather Model vs. Static Flatline Extrapolation
A baseline afternoon measurement ($h = 15:00$) yields $T_{\text{current}} = 34.0^\circ\text{C}$ and $H_{\text{current}} = 50.0\%$, producing a fan power draw of $P_{\text{current}} = 1.82\text{ W}$ at 75% speed.

#### Method A: Static Linear Extrapolation
Assumes the peak afternoon condition persists continuously over a 30-day billing cycle:
$$E_{\text{daily, static}} = 1.82\text{ W} \times 24\text{ h} = 43.68\text{ Wh} = 0.04368\text{ kWh}$$
$$E_{\text{monthly, static}} = 0.04368\text{ kWh} \times 30\text{ days} = \mathbf{1.3104\text{ kWh}}$$
$$\text{Cost}_{\text{static}} = 1.3104\text{ kWh} \times \text{₹}8.50/\text{kWh} = \mathbf{\text{₹}11.14}$$

#### Method B: Aeronode 24-Hour Diurnal Sinusoidal Model
The mathematical model simulates natural solar temperature and humidity cycles across 24 hourly steps ($h \in \{0, \dots, 23\}$):
$$T_h = T_{\text{avg}} + 4.0 \cdot \sin\left(\frac{(h - 9)\pi}{12}\right), \quad T_{\text{avg}} = 30.0^\circ\text{C}$$
$$H_h = H_{\text{avg}} + 8.0 \cdot \sin\left(\frac{(h + 3)\pi}{12}\right), \quad H_{\text{avg}} = 58.0\%$$

### Table 3: 24-Hour Diurnal Simulation and Neural Power Inference Trace
| Hour ($h$) | Time | Diurnal Temp ($T_h$) | Diurnal Humidity ($H_h$) | Fan Speed | Predicted Power $P(T_h, H_h)$ | Hourly Energy |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | 12:00 AM | $27.17^\circ\text{C}$ | $63.66\%$ | 20% (Night Idle) | $0.45\text{ W}$ | 0.45 Wh |
| **3** | 03:00 AM | $26.00^\circ\text{C}$ (Trough) | $66.00\%$ (Peak) | 15% (Minimum) | $0.35\text{ W}$ | 0.35 Wh |
| **6** | 06:00 AM | $27.17^\circ\text{C}$ | $63.66\%$ | 20% (Night Idle) | $0.45\text{ W}$ | 0.45 Wh |
| **9** | 09:00 AM | $30.00^\circ\text{C}$ | $58.00\%$ | 45% (Moderate) | $1.02\text{ W}$ | 1.02 Wh |
| **12** | 12:00 PM | $32.83^\circ\text{C}$ | $52.34\%$ | 65% (Warm) | $1.55\text{ W}$ | 1.55 Wh |
| **15** | 03:00 PM | $34.00^\circ\text{C}$ (Peak) | $50.00\%$ (Trough) | 75% (High) | $1.82\text{ W}$ | 1.82 Wh |
| **18** | 06:00 PM | $32.83^\circ\text{C}$ | $52.34\%$ | 65% (Warm) | $1.55\text{ W}$ | 1.55 Wh |
| **21** | 09:00 PM | $30.00^\circ\text{C}$ | $58.00\%$ | 45% (Moderate) | $1.02\text{ W}$ | 1.02 Wh |
| **Daily Sum** | **24 Hours** | **Mean: $30.00^\circ\text{C}$** | **Mean: $58.00\%$** | **Dynamic** | **Mean: $1.18\text{ W}$** | **$\mathbf{28.32\text{ Wh}}$** |

Aggregating the 24 hourly energy components:
$$E_{\text{daily, diurnal}} = \sum_{h=0}^{23} P(T_h, H_h) = \mathbf{28.32\text{ Wh}} = 0.02832\text{ kWh}$$
$$E_{\text{monthly, diurnal}} = 0.02832\text{ kWh} \times 30 = \mathbf{0.8496\text{ kWh}}$$
$$\text{Cost}_{\text{diurnal}} = 0.8496\text{ kWh} \times \text{₹}8.50 = \mathbf{\text{₹}7.22}$$

**Forecasting Variance:**
$$\Delta \text{Cost} = \text{₹}11.14 - \text{₹}7.22 = \mathbf{\text{₹}3.92} \quad \left(\frac{3.92}{11.14} \approx \mathbf{35.19\%\text{ static overestimation}}\right)$$
*Finding:* Static models overestimate monthly power consumption by 35.2%. Incorporating the diurnal model prevents unnecessary budget-guard throttling and maintains user comfort.

---

## 6. Technical & Theoretical Breakdown

### 6.1 Discrete Transistor Logic Inversion & Level Shifting (CO1, CO2)
Standard logic gates and microcontrollers have defined input/output logic voltage levels ($V_{IL}, V_{IH}, V_{OL}, V_{OH}$). The ESP32 operates at 3.3V LVTTL logic levels:
$$V_{OL} \approx 0\text{V}, \quad V_{OH} \approx 3.3\text{V}$$
However, the power switching device (IRFZ44N) is an N-channel enhancement MOSFET requiring a gate threshold voltage $V_{GS(\text{th})}$ between 2.0V and 4.0V, and requires $V_{GS} \ge 5.0\text{V} - 10.0\text{V}$ to minimize channel on-resistance ($R_{DS(\text{on})}$). If driven directly from a 3.3V GPIO pin, the device operates in the resistive/triode region, resulting in excessive heat dissipation and failure to supply rated motor current.

To overcome this, a discrete NPN transistor (BC547) forms an **inverter / level-shifter stage**:
1. **Logic HIGH Input ($V_{\text{in}} = 3.3\text{V}$):** Base current flows via $R_A = 330\ \Omega$, driving the BC547 into saturation ($V_{CE(\text{sat})} \approx 0.1\text{V}$). This shunts the MOSFET gate to ground ($V_{GS} \approx 0.1\text{V} < V_{GS(\text{th})}$), turning the MOSFET **OFF**.
2. **Logic LOW Input ($V_{\text{in}} = 0\text{V}$):** The BC547 enters cut-off ($I_B = 0, I_C \approx 0$). The pull-up resistor $R_B = 330\ \Omega$ pulls the MOSFET gate up to the +5V rail ($V_{GS} = 5.0\text{V} > V_{GS(\text{th})}$), turning the MOSFET fully **ON**.

### Table 4: Discrete Inverter Switching Truth Table
| Microcontroller GPIO18 (Input) | BC547 State | Collector Voltage ($V_C = V_{GS}$) | IRFZ44N MOSFET State | Fan Actuation |
| :---: | :---: | :---: | :---: | :---: |
| **Logic 0 (0.0 V)** | Cut-off | $+5.0\text{ V}$ | **Fully Saturated (ON)** | **100% Speed (Motor Running)** |
| **Logic 1 (3.3 V)** | Saturated | $\approx 0.1\text{ V}$ | **Cut-off (OFF)** | **0% Speed (Motor De-energized)** |

Because the hardware stage inverts the control signal, the firmware implements an inverted mapping:
$$\text{Duty Cycle}_{\text{LEDC}} = 255 - \left(\frac{\text{Target Speed \%}}{100} \times 255\right)$$
During system power-on reset, microcontrollers initialize GPIO pins as floating inputs. The firmware immediately executes `ledcWrite(fanPin, 255)` on boot to pull the gate to ground, preventing accidental motor spin-up before system stabilization.

### 6.2 Microprocessor Architecture, LEDC Timers & Memory-Mapped Registers (CO4, CO5)
The ESP32 features a dual-core 32-bit Tensilica Xtensa LX6 microprocessor. Rather than utilizing software delays to generate PWM—which consumes CPU cycles and introduces jitter—the firmware leverages the dedicated **LEDC (LED Control) hardware timer peripheral**:
- **Clock Pre-scaler & Dividers:** Derived from the 80 MHz APB bus clock ($f_{\text{APB}}$), divided to generate a stable 25 Hz reference timebase.
- **Counter Architecture:** Configured for 8-bit resolution, providing 256 discrete duty cycle steps ($0 \le N \le 255$).
- **Compare Registers & Zero CPU Overhead:** The hardware counter continuously increments; the output pin switches when the counter matches the value in the LEDC compare register. Once loaded, PWM modulation occurs autonomously in hardware with zero CPU intervention, freeing both processor cores for sensor acquisition, SoftAP packet handling, and HTTP request servicing.

### 6.3 Inductive Transient Dynamics & Flyback Diode Clamping (CO1, CO3)
The DC fan motor contains stator windings possessing inductance $L \approx 15\text{ mH}$ and internal resistance $R$. During conduction, magnetic energy is stored within the inductor:
$$W_L = \frac{1}{2} L I_D^2 = \frac{1}{2}(0.015\text{ H})(0.4\text{ A})^2 = 1.2\text{ mJ}$$
When the MOSFET switches off rapidly within $dt \approx 100\text{ ns}$, the collapsing magnetic flux induces a counter-electromotive force governed by Faraday’s and Lenz’s laws:
$$\mathcal{E}_{\text{back}} = -L \frac{di}{dt} = -(0.015\text{ H}) \left( \frac{-0.4\text{ A}}{100 \times 10^{-9}\text{ s}} \right) = \mathbf{+60{,}000\text{ V (Unclamped)}}$$
Without protection, this large transient appears at the MOSFET Drain terminal, far exceeding the IRFZ44N breakdown rating ($V_{DSS} = 55\text{V}$) and destroying the semiconductor junction.

A **1N4007 power diode** is connected in anti-parallel across the motor terminals (cathode tied to +5V, anode tied to MOSFET Drain). When the MOSFET turns off and the Drain voltage attempts to rise above +5V, the diode becomes forward-biased at $V_F \approx 0.7\text{V}$, clamping the Drain voltage:
$$V_{\text{Drain, clamped}} = V_{DD} + V_F = 5.0\text{V} + 0.7\text{V} = \mathbf{5.7\text{ V}}$$
The stored inductive energy recirculates safely through the diode-motor loop with an exponential current decay time constant $\tau_{\text{decay}} = L / R$, safeguarding the MOSFET channel.

### 6.4 Client-Side Deep Neural Network Architecture & Continuous Learning (CO2, CO6)
Client-side ML inference executes entirely in JavaScript using **TensorFlow.js**.

#### Neural Network Topology:
$$\mathbf{x} \in \mathbb{R}^3 \xrightarrow{\text{Dense}(16, \text{ReLU})} \mathbf{h}_1 \xrightarrow{\text{Dense}(8, \text{ReLU})} \mathbf{h}_2 \xrightarrow{\text{Dense}(2, \text{Linear})} \hat{\mathbf{y}} \in \mathbb{R}^2$$

- **Input Features ($\mathbf{x}$):** Normalized Temperature ($T_{\text{norm}}$), Normalized Humidity ($H_{\text{norm}}$), and Diurnal Minute ($t_{\text{norm}} = \text{minutes} / 1440$).
- **Hidden Layers:** Layer 1 (16 neurons, ReLU activation) and Layer 2 (8 neurons, ReLU activation), capturing non-linear environmental relationships.
- **Output Nodes ($\hat{\mathbf{y}}$):** Continuous real-valued predictions for Power Draw ($\hat{y}_1$, Watts) and Session Cost ($\hat{y}_2$, INR) under linear activation.
- **Optimization:** Trained using the Adam optimizer ($\alpha = 0.01$) against a Mean Squared Error (MSE) loss function:
  $$\text{MSE} = \frac{1}{n}\sum_{i=1}^n (y_i - \hat{y}_i)^2$$
- **Continuous Learning Pipeline:** Seeded with 800 historical data points to eliminate cold starts. Operational samples with $P > 0$ are appended to the archive. For every 10 active samples accumulated, the model retrains in the background for 40 epochs (batch size 16) and serializes its updated weights directly to browser `localStorage`.

---

## 7. Student Tasks
1. **Digital Logic Truth Table & Inversion Trace (CO1, CO2):** Construct the input-output truth table for the BC547 BJT inverter stage, derive the complementary PWM equation, and explain how firmware initialization ensures a safe power-on boot state.
2. **Inductive Transient & Clamping Calculation (CO1, CO3):** Using Faraday's Law ($\mathcal{E} = -L \frac{di}{dt}$), calculate the unclamped back-EMF spike produced by interrupting a $0.4\text{ A}$ current across a $15\text{ mH}$ coil in $100\text{ ns}$. Show how the 1N4007 diode clamps the Drain voltage to 5.7V.
3. **Switching vs. Conduction Loss Evaluation (CO1, CO5):** Calculate the total power dissipation of the IRFZ44N MOSFET at $f_{\text{sw}} = 25\text{ Hz}$ and $f_{\text{sw}} = 25\text{ kHz}$. Justify why the 25 Hz frequency eliminates the need for an external heatsink.
4. **24-Hour Diurnal Climate Model Trace (CO2, CO6):** Compute the hourly temperatures and humidities across a 24-hour diurnal cycle for a baseline temperature of $30^\circ\text{C}$ and relative humidity of $58\%$. Compare the resulting monthly energy consumption against static linear extrapolation.
5. **Architectural Improvements & Trade-Off Analysis (CO4, CO5):** Propose two architectural enhancements for the embedded system (such as low-side current sensing via ADC or ESP-NOW connectionless mesh networking) and evaluate their trade-offs in terms of register overhead, memory consumption, and circuit complexity.

---

## Visual Summary / Technical Poster Representation

```
+---------------------------------------------------------------------------------------------------------------------------+
| 1. BJT Digital Logic Inversion & Truth Table (CO1, CO2)                                                                   |
|                                                                                                                           |
|   GPIO18 Input (ESP32)       BC547 BJT State       IRFZ44N Gate Voltage (V_GS)   Fan Motor Actuation                      |
|   --------------------       ---------------       ---------------------------   -------------------                      |
|   Logic 1 (3.3V)             Saturated (ON)        Pulled to GND (~0.1V)         OFF (0% Duty Cycle)                      |
|   Logic 0 (0.0V)             Cut-off (OFF)         Pulled to +5V (5.0V)          ON (100% Duty Cycle)                     |
|                                                                                                                           |
|   Complementary PWM Equation: Duty_Physical = 255 - Duty_Logical                                                          |
|   Boot Safety Rule: Firmware writes 255 to GPIO18 on initialization to hold Gate at 0V, preventing uncommanded spin-up.  |
+---------------------------------------------------------------------------------------------------------------------------+
| 2. Inductive Back-EMF Transient & Flyback Diode Clamping (CO1, CO3)                                                       |
|                                                                                                                           |
|   Without Clamping Diode:                                    With 1N4007 Anti-Parallel Diode:                             |
|   V_spike = V_DD + |L * (di / dt)|                           V_Drain = V_DD + V_Forward                                   |
|   V_spike = 5V + |15mH * (0.4A / 100ns)|                     V_Drain = 5.0V + 0.7V = 5.7V                                 |
|   V_spike = 5V + 60,000V ==> MOSFET Avalanche Destruction!   MOSFET safely protected (5.7V << 55V V_DSS rating)           |
+---------------------------------------------------------------------------------------------------------------------------+
| 3. Thermal Dissipation Trade-Off: 25 Hz vs 25 kHz PWM (CO1, CO5)                                                          |
|                                                                                                                           |
|   Dissipation Component      25 Hz PWM (Aeronode Edge Node)     25 kHz PWM (Conventional High-Freq)                       |
|   ---------------------      ------------------------------     ----------------------------------                       |
|   Conduction Loss (P_cond)   4.48 mW                            4.48 mW                                                   |
|   Switching Loss (P_sw)      0.033 mW                           33.35 mW                                                  |
|   Total Transistor Loss      4.51 mW                            37.83 mW (8.4x higher dissipation!)                       |
|   Heatsink Required?         NO (Ambient air cooling)           YES (Requires extruded aluminum fin)                      |
+---------------------------------------------------------------------------------------------------------------------------+
| 4. Energy Forecasting: Diurnal Weather Cycle vs Static Extrapolation (CO2, CO6)                                           |
|                                                                                                                           |
|   30-Day Monthly Energy Projection (Baseline 34 deg C afternoon, tariff = INR 8.50/kWh):                                 |
|   Static Linear Model:   [=======================================================]  1.31 kWh  (INR 11.14)                 |
|   Aeronode Diurnal Model: [===================================]                      0.85 kWh  (INR 7.22)                  |
|                                                                                                                           |
|   Variance: INR 3.92 (Static model overestimates by 35.2%). Eliminates false budget alarms and premature throttling.      |
+---------------------------------------------------------------------------------------------------------------------------+
| 5. System Architectural Improvements & Justifications (CO4, CO5)                                                          |
|                                                                                                                           |
|   Improvement 1: Closed-Loop Current Sensing via ADC                                                                      |
|   - Insert a 0.1 ohm shunt between MOSFET Source and GND, sampled by ESP32 ADC1.                                          |
|   Justification: Real-time motor current feedback enables stall detection and bearing fault diagnostics.                  |
|                                                                                                                           |
|   Improvement 2: Multi-Node ESP-NOW Mesh Networking                                                                        |
|   - Replace standalone Wi-Fi AP with peer-to-peer ESP-NOW protocol across multiple rooms.                                 |
|   Justification: Eliminates TCP/IP handshake overhead, enabling synchronized multi-zone ventilation with <5 ms latency.   |
+---------------------------------------------------------------------------------------------------------------------------+
```

---

## 8. Conclusion
This case study demonstrates the hardware-software integration of microcontroller architectures, digital logic switching, and edge computing. The key conclusions are:
1. **Transistor Logic Interfacing:** Driving power MOSFETs from 3.3V microprocessor logic requires dedicated level shifting. The BC547 BJT inverter ensures complete gate saturation at 5V, while selecting a 25 Hz PWM frequency limits dynamic switching loss to $0.033\text{ mW}$, enabling heatsink-free operation.
2. **Inductive Transient Protection:** Inductive back-EMF spikes from DC motors reach hazardous voltages ($>60\text{ kV}$ theoretical unclamped). The 1N4007 freewheeling diode safely clamps the Drain voltage to 5.7V, protecting the semiconductor channel.
3. **Physics-Informed Edge AI:** Integrating a 24-hour diurnal sinusoidal climate model with a client-side neural network eliminates the 35.2% overestimation inherent in static linear forecasting, enabling precise autonomous budget management without cloud dependence.

---

## References
1. Baicu, L. M., Andrei, M., Ifrim, G. A., & Dimitrievici, L. T. (2024). *Embedded IoT Design for Bioreactor Sensor Integration*. Sensors, 24(20), 6587. https://doi.org/10.3390/s24206587
2. Grzesik, P., & Mrozek, D. (2024). *Combining Machine Learning and Edge Computing: Opportunities, Challenges, Platforms, Frameworks, and Use Cases*. Electronics, 13(3), 640. https://doi.org/10.3390/electronics13030640
3. Shen, Y., Wei, R., & Xu, L. (2018). *Energy Consumption Prediction of a Greenhouse and Optimization of Daily Average Temperature*. Energies, 11(1), 65. https://doi.org/10.3390/en11010065
4. Smilkov, D., Thorat, N., Assogba, Y., et al. (2019). *TensorFlow.js: Machine Learning for the Web and Beyond*. arXiv. https://doi.org/10.48550/arxiv.1901.05350
5. R. P. Jain, *Modern Digital Electronics*, 3rd ed., Tata McGraw-Hill, 2003.
6. A. S. Sedra and K. C. Smith, *Microelectronic Circuits*, Oxford University Press.
7. James Antonakos, *The Pentium Microprocessor*, Pearson Education, 2004.

---

## 9. CO–PO–PSO Mapping of the Case Study
*Course: CS2302 – Logic Design and Microprocessor (LDM)*  
*Mapping Scale: 3 = High Contribution; 2 = Moderate Contribution; 1 = Low Contribution; – = No Direct Contribution.*

### Table 5: Case Study Component to PO & PSO Mapping Matrix
| Case Study Components | CO Mapping | PO1 | PO2 | PO3 | PO4 | PO5 | PO6 | PO7 | PO8 | PO9 | PO10 | PO11 | PSO1 | PSO2 | PSO3 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **BJT Digital Inverter & Complementary PWM Truth Table** | CO1, CO2 | 3 | 3 | 2 | – | 2 | – | 1 | – | 1 | – | 1 | 3 | 2 | 1 |
| **Inductive Transient Modeling & Flyback Clamping Analysis** | CO1, CO3 | 3 | 3 | 3 | – | 2 | – | 1 | – | 1 | – | 1 | 3 | 2 | 1 |
| **MOSFET Switching Loss Analysis (25 Hz vs. 25 kHz)** | CO1, CO5 | 3 | 3 | 3 | 2 | 2 | – | 1 | – | 1 | – | 1 | 3 | 3 | 2 |
| **Microprocessor LEDC Hardware Timer & Register Operation** | CO4, CO5 | 3 | 3 | 2 | 2 | 3 | – | 1 | – | 1 | – | 1 | 3 | 3 | 2 |
| **Diurnal Weather Regression & Autonomous Budget Guard** | CO2, CO6 | 3 | 3 | 3 | 2 | 3 | 1 | 1 | – | 2 | 1 | 2 | 3 | 3 | 3 |
| **Overall Case Study Contribution** | **CO1–CO6** | **3** | **3** | **2.6** | **2.0** | **2.4** | **1.0** | **1.0** | **–** | **1.4** | **1.0** | **1.2** | **3.0** | **2.6** | **1.8** |

### Table 6: CS2302 Course Outcomes (CO) Addressed by the Case Study
| Course Outcome (CO) | Official Statement from CS2302 Syllabus | How It Is Addressed in This Case Study |
| :--- | :--- | :--- |
| **CO1** (Understand L2) | *Discuss fundamental concepts of digital electronics and logic minimization techniques to solve logic design problems.* | Explains discrete BJT NOT-gate logic inversion, voltage threshold conversion ($V_{IL}, V_{IH}$), and truth table generation. |
| **CO2** (Apply L3) | *Design and implement Combinational Logic Circuits.* | Implements the complementary level-shifting combinational stage interfacing 3.3V microcontroller logic with 5V MOSFET gate. |
| **CO3** (Apply L3) | *Design and implement Sequential Logic Circuits.* | Models inductive coil energy decay time constants ($\tau = L/R$) and cyclic switching transients under sequential PWM pulses. |
| **CO4** (Understand L2) | *Interpret the architecture, internal organization, memory interfacing, and addressing modes of microprocessors.* | Details the microcontroller internal bus, GPIO memory-mapped register access, and zero-copy JSON buffer management. |
| **CO5** (Understand L2) | *Describe advanced processor concepts including architecture, pipelining, cache memory, branch prediction, and floating-point operations.* | Analyzes dedicated hardware timer-counter peripherals (LEDC) that operate in parallel with processor cores to eliminate CPU overhead. |
| **CO6** (Create L6) | *Develop, test, and debug basic programs / systems using instruction sets, directives, procedures, and macros.* | Formulates firmware and client-side AI algorithms (Project Item 13) implementing continuous learning and autonomous budget guards. |
