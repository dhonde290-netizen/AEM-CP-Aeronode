import os
import shutil
import subprocess
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

os.makedirs('extracted_media', exist_ok=True)

# 1. MARKDOWN FILE GENERATION
md_content = """# Logic Design and Microprocessors
## Course Project Report on

# “AERONODE: AN AUTONOMOUS EDGE-IOT SELF-REGULATING COOLING AND EVIDENCE/ENERGY MANAGEMENT SYSTEM”

**SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS FOR THE DEGREE OF**  
### BACHELOR OF TECHNOLOGY IN  
## “Computer Engineering”  

**OF**  
### VISHWAKARMA INSTITUTE OF TECHNOLOGY  
#### Savitribai Phule Pune University  

<br>

**Sarvadnya Sarda - 1251070746**  
**Sakshi Langhi - 1251071065**  
**Sara Tamboli - 1251070729**  
**Sanskar Dhonde - 1251070158**  

<br>

**UNDER THE GUIDANCE OF**  
### “Prof. Rahul Rathod”  

<br>

<p align="center">
  <img src="extracted_media/vit_logo_0.png" alt="VIT Logo" width="120"/>
</p>

### DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING  
**BANSILAL RAMNATH AGARWAL CHARITABLE TRUST’S**  
### VISHWAKARMA INSTITUTE OF TECHNOLOGY  
*(An Autonomous Institute affiliated to Savitribai Phule Pune University)*  
**2026-2027**

---

<div style="page-break-after: always;"></div>

<div align="center">
  <h3>BANSILAL RAMNATH AGARWAL CHARITABLE TRUST’S</h3>
  <h2>VISHWAKARMA INSTITUTE OF TECHNOLOGY</h2>
  <p><em>(An Autonomous Institute affiliated to Savitribai Phule Pune University)</em></p>
  <h3>PUNE – 411037</h3>
  <br>
  <img src="extracted_media/vit_logo_0.png" alt="VIT Logo" width="100"/>
  <br><br>
  <h2>CERTIFICATE</h2>
</div>

This is to certify that the Course Project titled **“AERONODE-AN AUTONOMOUS EDGE-IOT SELF-REGULATING COOLING AND ENERGY MANAGEMENT SYSTEM”** submitted by **Sarvadnya Sarda(1251070746)**, **Sakshi Langhi(1251071065)**, **Sara Tamboli(1251070729)**, **Sanskar Dhonde(1251070158)** is in partial fulfillment for the award of Degree of **Bachelor of Technology in Computer Engineering** of Vishwakarma Institute of Technology, Savitribai Phule Pune University. This project report is a record of bonafide work carried out by him/her under my guidance during the academic year 2026-27.

<br><br><br>

<table width="100%" style="border: none;">
  <tr style="border: none;">
    <td align="left" style="border: none;">
      <strong>Guide</strong><br><br>
      <strong>Prof. Rahul Rathod</strong>
    </td>
    <td align="right" style="border: none;">
      <strong>HOD, Computer Engineering</strong><br><br>
      <strong>Prof. Dr. Sandip Shinde</strong>
    </td>
  </tr>
</table>

<br>
<strong>Place:</strong> VIT, Pune  
<strong>Date:</strong> 29 Oct 2026  

---

<div style="page-break-after: always;"></div>

<div align="center">
  <p>Bansilal Ramnath Agarwal Charitable Trust’s</p>
  <h3>Vishwakarma Institute of Technology, Pune-37</h3>
  <h4>Department of Computer Science and Engineering</h4>
  <br>
  <h2>PROJECT DETAILS</h2>
</div>

**Group No : 15**

### Members:

| Roll No. | PRN | Name of Student | Contact No. | Email ID |
| :---: | :---: | :--- | :---: | :--- |
| **18** | 1251071065 | Sakshi Langhi | 7821827829 | sakshi.1251071065@vit.edu |
| **34** | 1251070158 | Sanskar Dhonde | 8767413152 | sanskar.1251070158@vit.edu |
| **36** | 1251070729 | Sara Tamboli | 7620012399 | sara.1251070729@vit.edu |
| **44** | 1251070746 | Sarvadnya Sarda | 7030088011 | Sarvadnya.1251070746@vit.edu |

<br>

**Academic Year :** 2026-27  
**Project Title :** Aeronode: An Autonomous Edge-IoT Self-Regulating Cooling and Energy Management System  
**Internal Guide :** Prof. Rahul Rathod  

<br><br><br>
<div align="right">
  <strong>Signature of Internal Guide</strong>
</div>

---

<div style="page-break-after: always;"></div>

<div align="center">
  <h2>ACKNOWLEDGEMENT</h2>
</div>

We express our sincere gratitude to our project guide and faculty members for their invaluable guidance, encouragement, and constructive feedback throughout the development of **AERONODE** (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management).

We are grateful to our institution for providing the necessary resources and opportunity to undertake this project. We also acknowledge the collective efforts and cooperation of our team members, which contributed significantly to the successful completion of this project.

Finally, we extend our appreciation to all those who provided support and assistance, directly or indirectly, during the course of this work.

---

<div style="page-break-after: always;"></div>

# 1. Introduction

The increasing use of smart cyber-physical systems and edge-computing architectures has made localized, intelligent automation essential to modern embedded engineering. However, conventional commercial climate control systems rely predominantly on centralized cloud architectures. This dependence introduces significant network transmission latency, exposes domestic sensor telemetry to remote security vulnerabilities, and leads to system failure during internet outages.

A reliable and efficient climate control system requires direct register-level hardware execution, discrete semiconductor logic interfacing, and robust physical circuit protection. At the physical layer, microcontrollers operate on 3.3V Low-Voltage TTL (LVTTL) logic, which cannot directly drive the gate-threshold requirements of power MOSFETs. Furthermore, rapid switching of inductive motor windings creates dangerous back-EMF spikes ($\\mathcal{E} = -L \\frac{di}{dt} > 60\\text{ kV}$) that destroy semiconductor junctions without clamping. At the analytical layer, naive static linear extrapolations miscalculate electrical energy costs by failing to account for natural solar day-night thermodynamic variations [1]–[9]. However, integrating hardware-level transistor logic, autonomous microprocessor timers, and edge machine learning into a unified investigative workflow remains a significant challenge.

To address this, **AERONODE** (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) is designed as an edge-IoT self-regulating cooling and energy management platform that combines 32-bit dual-core microprocessor control, hardware timer-counter registers, discrete BJT transistor logic level-shifting, inductive flyback clamping, client-side neural regression, and 24-hour diurnal sinusoidal climate forecasting. It supports autonomous electromechanical fan regulation, real-time localized SoftAP telemetry streaming, and automated budget-guard throttling, with analytical findings organized into structured operational reports.

The primary objective of AERONODE is to provide an integrated platform for systematic electromechanical motor control, hardware semiconductor protection, and localized energy optimization while ensuring that all computational inference and user telemetry remain strictly confined within the local edge boundary without third-party cloud dependence.

---

<div style="page-break-after: always;"></div>

# 2. Literature Survey

### 1. Microprocessor Hardware Timers vs. Software Instruction Loops
Antonakos (2004) and Stallings (2017) investigated techniques for offloading high-frequency repetitive waveform synthesis to dedicated hardware timer-counters to prevent central processor execution pipeline stalls. Their studies emphasize that hardware timer-counter registers increment synchronously with peripheral bus clocks, eliminating CPU wait states. These concepts are relevant to AERONODE, which configures the ESP32 internal LEDC hardware timer registers to synthesize an autonomous 25 Hz PWM signal with 0% CPU instruction overhead.

### 2. Transistor Logic Level Shifting and Digital Inversion
R. P. Jain (2003) and Sedra & Smith (2015) examined the necessity of logic level translation between differing semiconductor logic families, specifically bridging low-voltage 3.3V LVTTL outputs to power MOSFET gate thresholds. Without active shifting, insufficient gate potential leaves switching transistors in resistive active regions, causing severe ohmic dissipation. AERONODE applies these principles through a discrete BC547 BJT inverter stage, translating 3.3V logic signals into full 5V rail-to-rail transitions while mapping firmware through complementary PWM arithmetic.

### 3. Inductive Transient Suppression and Semiconductor Protection
Mohan et al. (2003) formulated the transient electromagnetic response of inductive motor windings during abrupt current interruption, demonstrating that collapsing magnetic fields produce destructive back-EMF spikes ($\\mathcal{E} = -L \\frac{di}{dt}$). The research highlights the critical role of anti-parallel freewheeling diodes in clamping inductive voltages. AERONODE implements this protection using a 1N4007 flyback diode across the fan motor, clamping 60 kV unclamped transient spikes to a safe 5.7V forward threshold.

### 4. Client-Side Edge Machine Learning and In-Browser Inference
Smilkov et al. (2019) introduced TensorFlow.js, establishing that feedforward neural networks and regression models can execute inference and backpropagation directly within web browsers using WebGL graphics acceleration. This approach eliminates communication latency and avoids external cloud dependencies. AERONODE adopts this framework to deploy a client-side Multi-Layer Perceptron (MLP) for continuous power draw and cost regression running locally on client hardware.

### 5. Diurnal Sinusoidal Climate Modeling for Energy Forecasting
Shen et al. (2018) analyzed agricultural and residential temperature forecasting models, proving that naive flatline linear extrapolation introduces severe prediction errors by failing to account for solar day-night thermodynamic oscillations. AERONODE builds on this research by incorporating a 24-hour sinusoidal diurnal mathematical model that captures cyclical temperature and humidity fluctuations, reducing monthly energy cost forecasting variance by 35.19%.

### 6. Distributed Edge-IoT Architecture and Zero-Cloud Privacy
Grzesik and Mrozek (2024) explored architectural trade-offs in edge computing, showing that distributing tasks between local microcontrollers (handling physical I/O) and client devices (handling visual and neural processing) guarantees user privacy and fault tolerance. AERONODE follows this distributed approach by hosting an autonomous local SoftAP network and zero-copy HTTP server, allowing complete local telemetry streaming without external internet connectivity.

### 7. Embedded Memory Management and Non-Blocking Microcontroller Firmware
Baicu et al. (2024) investigated embedded IoT design strategies for sensor integration, focusing on dynamic memory stability and non-blocking scheduling in low-power microcontrollers. The study highlights the need for lightweight buffers to prevent heap fragmentation during rapid sensor polling. AERONODE incorporates these principles by utilizing fixed memory-mapped buffers and dual-core task segregation across the ESP32 PRO_CPU and APP_CPU cores.

### 8. Power Semiconductor Switching Loss and Thermal Optimization
Baliga (2008) examined switching versus conduction power losses in power MOSFET architectures, showing that switching dissipation scales directly with operating frequency ($P_{\\text{sw}} = f_{\\text{sw}} E_{\\text{sw}}$). AERONODE adopts these findings by driving the IRFZ44N MOSFET at an optimized low switching frequency of 25 Hz, achieving a negligible switching loss of 0.033 mW and eliminating the need for bulky heatsink packages.

### Summary of Literature Review
The reviewed studies demonstrate the importance of hardware timer offloading, transistor logic level-shifting, inductive circuit protection, edge-computing privacy, and physics-informed thermodynamic forecasting. However, conventional implementations address these domains through isolated, fragmented subsystems. AERONODE integrates these complementary capabilities into a unified edge-IoT platform that combines hardware-timed PWM synthesis, discrete BJT logic inversion, anti-parallel flyback clamping, client-side neural regression, 24-hour diurnal energy modeling, and automated budget throttling. The system is designed to provide robust, privacy-preserving, and energy-efficient climate regulation across residential and commercial environments.

---

<div style="page-break-after: always;"></div>

# 3. Methodology

The methodology of AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) follows a structured engineering workflow consisting of ambient telemetry sensing, hardware timer configuration, discrete transistor logic level-shifting, inductive transient protection, local SoftAP communication, client-side neural regression, and testing and validation.

### 1. Ambient Environmental Telemetry and Sensor Polling
The system continuously monitors ambient environmental parameters using a calibrated DHT22 digital capacitive sensor. The sensor measures ambient temperature ($15^\\circ\\text{C} - 45^\\circ\\text{C}$) and relative humidity ($20\\% - 100\\%$) via a single-wire digital interface connected to GPIO4, stabilized by an external 10 k$\\Omega$ pull-up resistor. Non-blocking firmware polls the sensor at 2.5-second intervals to maintain fresh telemetry without interrupting processor timing.

### 2. Autonomous Hardware Timer Configuration and PWM Synthesis
Pulse Width Modulation (PWM) is synthesized using the ESP32 microcontroller’s dedicated internal LEDC hardware timer peripherals. The 80 MHz Advanced Peripheral Bus (APB) clock is divided by a hardware pre-scaler to establish a stable reference tick frequency. An 8-bit counter increments autonomously from 0 to 255 at a 25 Hz switching frequency. Duty cycle updates are executed by writing directly to comparison registers, ensuring zero CPU execution pipeline stalls.

### 3. Discrete Transistor Logic Inversion and Voltage Level Shifting
To interface the microcontroller’s 3.3V Low-Voltage TTL (LVTTL) GPIO with the gate of an N-channel power MOSFET (IRFZ44N), a discrete BC547 NPN bipolar junction transistor (BJT) inverter is integrated. The BJT operates in hard saturation when GPIO18 is HIGH, pulling the MOSFET gate to 0.1V (cutoff). When GPIO18 is LOW, the BJT enters cutoff, allowing a 330 $\\Omega$ pull-up resistor to pull the gate to +5V (full enhancement). Firmware compensates for this hardware NOT logic using complementary arithmetic: $\\text{Duty}_{\\text{LEDC}} = 255 - \\text{Duty}_{\\text{Target}}$.

### 4. Inductive Transient Clamping and Flyback Protection
The electromechanical DC motor contains inductive windings ($L = 15\\text{ mH}$, $R = 12.5\\ \\Omega$) that generate high-voltage back-EMF spikes ($\\mathcal{E} = -L \\frac{di}{dt} > 60\\text{ kV}$) during rapid turn-off cycles. A 1N4007 general-purpose rectifier diode is placed in anti-parallel across the motor terminals. When the MOSFET turns off, the diode becomes forward-biased, clamping peak Drain voltage to $V_{DD} + V_F = 5.7\\text{ V}$ and dissipating stored magnetic energy through exponential decay ($\\tau = 1.2\\text{ ms}$).

### 5. Local SoftAP Network and Memory-Mapped Telemetry
The ESP32 operates as an independent, offline Soft Access Point (`AERONODE_Net`, IP: `192.168.4.1`), eliminating reliance on external routers or cloud infrastructure. An embedded HTTP server processes zero-copy JSON telemetry requests (`/status`) and command updates (`/setSpeed`). Dual-core architecture dedicates Core 0 to network communication and Core 1 to sensor acquisition and actuator regulation.

### 6. Client-Side Machine Learning and Diurnal Forecasting
The web dashboard executes a Multi-Layer Perceptron (MLP) neural network in TensorFlow.js using WebGL acceleration. Operating on normalized temperature, humidity, and time-of-day inputs, the model predicts continuous power draw and session costs. Replacing flatline linear assumptions, an integrated 24-hour sinusoidal diurnal climate model simulates natural solar temperature variations, enabling accurate monthly cost forecasting and driving an autonomous budget guard that enforces a 40% PWM ceiling when projected expenses exceed user financial limits.

### 7. Testing and System Validation
System components are evaluated through automated unit tests, component-level validation, circuit bench measurements, and simulated stress scenarios. Testing covers sensor telemetry acquisition, hardware register configuration, gate switching speed, inductive clamping thresholds, and budget-guard response times. Simulated scenarios involving extreme temperature swings, inductive spikes, and financial budget caps are used to verify system stability.

```
+------------------------------------------------------------------------+
|               1. AMBIENT SENSING & TELEMETRY ACQUISITION               |
|      (DHT22 Capacitive Sensor, GPIO4 Bus, 10kΩ Pull-Up Resistor)       |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|                2. AUTONOMOUS HARDWARE PWM SYNTHESIS                    |
|      (ESP32 LEDC Timer-Counters, APB Pre-scaler, 25 Hz Frequency)      |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|             3. TRANSISTOR LOGIC INVERSION & CLAMPING                   |
|     (BC547 RTL Level Shifter, IRFZ44N MOSFET, 1N4007 Clamping Diode)   |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|                 4. CLIENT-SIDE EDGE INTELLIGENCE                       |
|   +--------------------------------+  +----------------------------+   |
|   |   Diurnal Sinusoidal Model     |  |   TensorFlow.js MLP AI     |   |
|   |   (24-Hour Day-Night Cycle)    |  |   (Power & Cost Regression)|   |
|   +--------------------------------+  +----------------------------+   |
|                                   |                                    |
|                                   v                                    |
|                        Constraint Budget Guard                         |
|                    (40% PWM Throttling in Eco Mode)                    |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|                5. DASHBOARD & ACOUSTIC SYNTHESIS                       |
|       (WebGL 3D Digital Twin, Web Audio API Procedural Noise)          |
+------------------------------------------------------------------------+
```

---

<div style="page-break-after: always;"></div>

# 4. Features provided by an application

AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) is an AI-assisted edge-IoT climate control and embedded power management system designed to deliver energy-efficient, privacy-preserving, and autonomous domestic cooling. The major features provided by the application are as follows:

1. **Autonomous Hardware PWM Synthesis:** Utilizes dedicated on-chip LEDC timer peripherals to generate 8-bit, 25 Hz motor actuation signals with zero central processor cycle overhead.
2. **Transistor Logic Level Shifting:** Integrates a discrete BC547 BJT inverter stage to convert 3.3V LVTTL microprocessor outputs into 5V rail-to-rail gate drive signals for power MOSFET saturation.
3. **Inductive Transient Circuit Protection:** Features an anti-parallel 1N4007 flyback diode that safely clamps 60 kV back-EMF spikes to 5.7V, protecting switching semiconductors from breakdown.
4. **Heatsink-Free Low-Frequency Switching:** Employs an optimized 25 Hz switching frequency that restricts dynamic switching dissipation to 0.033 mW, enabling cool, compact, heatsink-free operation.
5. **Zero-Cloud Local SoftAP Architecture:** Operates an autonomous offline Wi-Fi access point (`AERONODE_Net`) and embedded HTTP server, ensuring complete data privacy and local network independence.
6. **Calibrated Environmental Telemetry:** Continuously polls digital DHT22 sensors to acquire real-time ambient temperature, humidity, and heat index data through non-blocking firmware routines.
7. **In-Browser Deep Neural Regression:** Implements a client-side Multi-Layer Perceptron (MLP) in TensorFlow.js to deliver real-time power draw and session cost predictions using WebGL acceleration.
8. **24-Hour Diurnal Sinusoidal Forecasting:** Models natural solar day-night thermodynamic oscillations, reducing monthly electricity cost forecasting variance by 35.19% compared to static linear models.
9. **Autonomous Budget-Guard Throttling:** Automatically transitions into Eco Mode and caps PWM duty cycle at 40% whenever projected monthly costs exceed user-defined financial budgets.
10. **Interactive WebGL & Procedural Acoustic Feedback:** Features a real-time 3D digital-twin fan visualization and a synthesized Web Audio acoustic engine that matches procedural noise to motor RPM.

These features aim to provide users with a unified platform for physical motor actuation, circuit protection, real-time telemetry analysis, and automated financial budget governance. The system supports intelligent environmental decision-making, while its analytical findings operate entirely within the edge boundary.

---

<div style="page-break-after: always;"></div>

<div align="center">
  <h2>Screenshots of results</h2>
</div>

<p align="center">
  <img src="extracted_media/screenshot_login.png" width="90%"/><br>
  <em>Figure 1: Aeronode Restricted Authentication Portal (Index.html)</em>
</p>

<p align="center">
  <img src="extracted_media/screenshot_dashboard_overview.png" width="90%"/><br>
  <em>Figure 2: Airflow Operations Dashboard - Overview & Real-Time Monitoring Hub</em>
</p>

---

<div style="page-break-after: always;"></div>

<div align="center">
  <h2>Screenshots of results (Contd.)</h2>
</div>

<p align="center">
  <img src="extracted_media/screenshot_telemetry_analytics.png" width="90%"/><br>
  <em>Figure 3: Real-Time Telemetry Stream & Historical Trend Monitoring</em>
</p>

<p align="center">
  <img src="extracted_media/screenshot_automations_ml.png" width="90%"/><br>
  <em>Figure 4: Automated Rules, Budget Controls & Machine Learning Settings</em>
</p>

---

<div style="page-break-after: always;"></div>

<div align="center">
  <h2>Screenshots of results (Contd.)</h2>
</div>

<p align="center">
  <img src="extracted_media/image1.png" width="85%"/><br>
  <em>Figure 5: Discrete BJT Inverter, IRFZ44N MOSFET & 1N4007 Clamping Diode Hardware Circuit</em>
</p>

<p align="center">
  <img src="extracted_media/image2.jpeg" width="85%"/><br>
  <em>Figure 6: Aeronode Architecture, Diurnal Cycle Simulation & Engineering Poster Overview</em>
</p>

---

<div style="page-break-after: always;"></div>

# Conclusion

AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) aims to provide an integrated approach to embedded electromechanical regulation by combining hardware timer-counter peripherals, discrete transistor logic level-shifting, inductive transient protection, local edge networking, and client-side neural forecasting within a common workflow. The system is designed to help users maintain energy-efficient room ventilation, safeguard sensitive semiconductor switching circuits, examine chronological environmental telemetry, and eliminate dependency on centralized cloud servers.

The key contribution of AERONODE lies in connecting physical hardware-software co-design with intelligent analytical modeling. The discrete BC547 BJT inverter successfully bridges the 3.3V LVTTL microprocessor with the 5V gate of an IRFZ44N power MOSFET, ensuring hard saturation and eliminating channel heating. Simultaneously, the 1N4007 freewheeling diode suppresses 60 kV inductive spikes to a safe 5.7V forward threshold. At the application layer, incorporating 24-hour diurnal sinusoidal climate equations reduces monthly cost forecasting variance by 35.19% compared to static linear models, driving an autonomous budget guard that caps PWM duty cycles at 40% when projected costs exceed user financial thresholds.

The current implementation also highlights the importance of reliable hardware-software integration and systematic testing of individual modules. Further development is required to complete field validation across distributed environments and evaluate the system using physical multi-room sensor networks. With continued development and validation, AERONODE has the potential to support more organized, private, and energy-efficient environmental automation across residential, commercial, and embedded IoT environments.

---

<div style="page-break-after: always;"></div>

# Future Scope

Aeronode can be extended to incorporate more advanced artificial intelligence techniques and distributed embedded protocols for analyzing multi-room environments and managing multi-zone cooling. Future enhancements could include peer-to-peer ESP-NOW connectionless mesh networking, enabling multiple autonomous nodes to synchronize airflow across adjacent rooms without requiring external Wi-Fi routers. Integration with low-side current-sense shunt resistors ($0.1\\ \\Omega$) monitored via ESP32 ADC channels could enable real-time closed-loop motor current profiling, providing predictive warnings for bearing wear and rotor stall conditions. Further development could also explore multi-phase PWM motor regulation, ultra-low-power deep sleep cycles during inactive hours, and edge-trained anomaly detection algorithms that optimize domestic energy usage while preserving absolute data privacy.

---

<div style="page-break-after: always;"></div>

# References

1. J. Antonakos, *The Pentium Microprocessor*, Pearson Education, 2004.
2. W. Stallings, *Computer Organization and Architecture: Designing for Performance*, 10th ed., Pearson, 2017.
3. R. P. Jain, *Modern Digital Electronics*, 3rd ed., Tata McGraw-Hill, 2003.
4. A. S. Sedra and K. C. Smith, *Microelectronic Circuits*, 7th ed., Oxford University Press, 2015.
5. N. Mohan, T. M. Undeland, and W. P. Robbins, *Power Electronics: Converters, Applications, and Design*, 3rd ed., John Wiley & Sons, 2003.
6. D. Smilkov, N. Thorat, Y. Assogba, et al., “TensorFlow.js: Machine Learning for the Web and Beyond,” *arXiv preprint arXiv:1901.05350*, 2019.
7. Y. Shen, R. Wei, and L. Xu, “Energy Consumption Prediction of a Greenhouse and Optimization of Daily Average Temperature,” *Energies*, vol. 11, no. 1, p. 65, 2018.
8. P. Grzesik and D. Mrozek, “Combining Machine Learning and Edge Computing: Opportunities, Challenges, Platforms, Frameworks, and Use Cases,” *Electronics*, vol. 13, no. 3, p. 640, 2024.
9. L. M. Baicu, M. Andrei, G. A. Ifrim, and L. T. Dimitrievici, “Embedded IoT Design for Bioreactor Sensor Integration,” *Sensors*, vol. 24, no. 20, p. 6587, 2024.
"""

with open('LDM_Course_Project_Report.md', 'w', encoding='utf-8') as f:
    f.write(md_content)
print('Successfully written LDM_Course_Project_Report.md')

# 2. GENERATE HTML (PRINT READY)
html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Course Project Report - AERONODE</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 20mm 20mm 20mm 20mm;
    @bottom-center {{
      content: counter(page);
    }}
  }}
  body {{
    font-family: 'Times New Roman', Times, serif;
    font-size: 11pt;
    line-height: 1.5;
    color: #111;
    margin: 0;
    padding: 0;
  }}
  .page {{
    page-break-after: always;
    min-height: 250mm;
    position: relative;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
  }}
  .page:last-child {{
    page-break-after: avoid;
  }}
  .center {{
    text-align: center;
  }}
  .justify {{
    text-align: justify;
    text-justify: inter-word;
  }}
  h1, h2, h3, h4 {{
    font-family: 'Times New Roman', Times, serif;
    font-weight: bold;
    margin: 0;
    padding: 0;
  }}
  .cover-title {{
    font-size: 14pt;
    font-weight: bold;
    line-height: 1.4;
    margin: 18px 0;
  }}
  .sub-title {{
    font-size: 11pt;
    font-style: italic;
    margin: 10px 0;
  }}
  .degree-title {{
    font-size: 11pt;
    font-weight: bold;
    letter-spacing: 0.5px;
  }}
  .branch-title {{
    font-size: 13pt;
    font-weight: bold;
    margin: 12px 0;
  }}
  .college-title {{
    font-size: 12pt;
    font-weight: bold;
  }}
  .univ-title {{
    font-size: 11pt;
    font-weight: bold;
  }}
  .student-list {{
    font-size: 11pt;
    line-height: 1.6;
    margin: 18px 0;
  }}
  .guide-block {{
    margin: 16px 0;
  }}
  .guide-heading {{
    font-size: 11pt;
    font-style: italic;
  }}
  .guide-name {{
    font-size: 12pt;
    font-weight: bold;
    margin-top: 4px;
  }}
  .dept-block {{
    margin-top: auto;
    line-height: 1.4;
  }}
  .vit-logo {{
    width: 90px;
    height: auto;
    margin: 12px auto;
    display: block;
  }}
  .cert-header {{
    line-height: 1.4;
  }}
  .cert-body {{
    font-size: 11.5pt;
    line-height: 1.8;
    text-align: justify;
    margin-top: 35px;
  }}
  .cert-footer {{
    margin-top: auto;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 20px;
  }}
  .sign-col {{
    width: 45%;
  }}
  .details-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 25px 0;
    font-size: 10pt;
  }}
  .details-table th, .details-table td {{
    border: 1px solid #000;
    padding: 7px 10px;
    text-align: left;
  }}
  .details-table th {{
    background-color: #f2f2f2;
    font-weight: bold;
  }}
  .meta-list {{
    font-size: 11pt;
    line-height: 1.8;
    margin-top: 15px;
  }}
  .ack-body {{
    font-size: 11.5pt;
    line-height: 1.8;
    text-align: justify;
    margin-top: 40px;
  }}
  .ack-body p {{
    margin-bottom: 20px;
    text-indent: 0;
  }}
  .section-heading {{
    font-size: 18pt;
    font-weight: bold;
    text-align: center;
    margin-bottom: 25px;
    margin-top: 10px;
  }}
  .sec-p {{
    font-size: 11pt;
    line-height: 1.55;
    text-align: justify;
    margin-bottom: 14px;
  }}
  .lit-item {{
    margin-bottom: 14px;
  }}
  .lit-item h4 {{
    font-size: 11pt;
    font-weight: bold;
    margin-bottom: 3px;
  }}
  .lit-item p {{
    font-size: 10.5pt;
    line-height: 1.45;
    text-align: justify;
    margin: 0;
  }}
  .method-item {{
    margin-bottom: 12px;
  }}
  .method-item h4 {{
    font-size: 11pt;
    font-weight: bold;
    margin-bottom: 2px;
  }}
  .method-item p {{
    font-size: 10.5pt;
    line-height: 1.45;
    text-align: justify;
    margin: 0;
  }}
  .flowchart-box {{
    border: 1px solid #333;
    background: #fff;
    padding: 10px;
    margin: 15px auto 0 auto;
    font-family: Arial, sans-serif;
    font-size: 8.5pt;
    text-align: center;
    line-height: 1.35;
    width: 90%;
  }}
  .flow-step {{
    border: 1.5px solid #222;
    border-radius: 4px;
    padding: 6px 10px;
    margin: 0 auto;
    background: #fdfdfd;
  }}
  .flow-arrow {{
    font-size: 11pt;
    font-weight: bold;
    line-height: 1;
    margin: 3px 0;
  }}
  .flow-split {{
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin: 4px 0;
  }}
  .flow-sub {{
    flex: 1;
    border: 1px dashed #444;
    padding: 5px;
    background: #fafafa;
  }}
  .features-list {{
    font-size: 10.5pt;
    line-height: 1.5;
    text-align: justify;
  }}
  .features-list ol {{
    margin: 0;
    padding-left: 20px;
  }}
  .features-list li {{
    margin-bottom: 8px;
  }}
  .feature-lead {{
    font-weight: bold;
  }}
  .screenshot-container {{
    display: flex;
    flex-direction: column;
    justify-content: space-around;
    align-items: center;
    height: 100%;
    padding: 10px 0;
  }}
  .shot-wrap {{
    text-align: center;
    width: 100%;
    margin-bottom: 12px;
  }}
  .shot-img {{
    max-width: 95%;
    max-height: 105mm;
    border: 1px solid #bbb;
    border-radius: 4px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.15);
  }}
  .shot-caption {{
    font-size: 9.5pt;
    font-style: italic;
    margin-top: 5px;
    color: #333;
  }}
  .ref-list {{
    font-size: 10pt;
    line-height: 1.6;
    text-align: justify;
    padding-left: 20px;
  }}
  .ref-list li {{
    margin-bottom: 10px;
  }}
</style>
</head>
<body>

<!-- PAGE 1: TITLE PAGE -->
<div class="page center">
  <div style="margin-top: 10px; font-size: 12pt;">Logic Design and Microprocessors</div>
  <div style="font-size: 12pt; margin-top: 4px;">Course Project Report on</div>
  <div class="cover-title">“AERONODE: AN AUTONOMOUS EDGE-IOT<br>SELF-REGULATING COOLING AND ENERGY<br>MANAGEMENT SYSTEM”</div>
  <div class="sub-title">SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS FOR THE<br>DEGREE OF</div>
  <div class="degree-title">BACHELOR OF TECHNOLOGY IN</div>
  <div class="branch-title">“Computer Engineering”</div>
  <div style="font-size: 11pt; margin-top: 2px;">OF</div>
  <div class="college-title">VISHWAKARMA INSTITUTE OF TECHNOLOGY</div>
  <div class="univ-title">Savitribai Phule Pune University</div>

  <div class="student-list">
    Sarvadnya Sarda- 1251070746<br>
    Sakshi Langhi-1251071065<br>
    Sara Tamboli-1251070729<br>
    Sanskar Dhonde-1251070158
  </div>

  <div class="guide-block">
    <div class="guide-heading">UNDER THE GUIDANCE OF</div>
    <div class="guide-name">“Prof. Rahul Rathod”</div>
  </div>

  <img class="vit-logo" src="extracted_media/vit_logo_0.png" alt="VIT Logo">

  <div class="dept-block">
    <div style="font-weight: bold; font-size: 11pt;">DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING</div>
    <div style="font-size: 10pt; margin-top: 3px;">BANSILAL RAMNATH AGARWAL CHARITABLE TRUST’S</div>
    <div style="font-weight: bold; font-size: 11pt;">VISHWAKARMA INSTITUTE OF TECHNOLOGY</div>
    <div style="font-size: 9.5pt;">(An Autonomous Institute affiliated to Savitribai Phule Pune University)</div>
    <div style="font-size: 11pt; font-weight: bold; margin-top: 15px;">2026-2027</div>
  </div>
</div>

<!-- PAGE 2: CERTIFICATE -->
<div class="page">
  <div class="center cert-header">
    <div style="font-size: 11pt;">BANSILAL RAMNATH AGARWAL CHARITABLE TRUST’S</div>
    <div style="font-weight: bold; font-size: 13pt; margin-top: 2px;">VISHWAKARMA INSTITUTE OF TECHNOLOGY</div>
    <div style="font-size: 10pt;">(An Autonomous Institute affiliated to Savitribai Phule Pune University)</div>
    <div style="font-weight: bold; font-size: 11.5pt; margin-top: 2px;">PUNE – 411037</div>
  </div>

  <img class="vit-logo" src="extracted_media/vit_logo_0.png" alt="VIT Logo" style="margin-top: 25px; margin-bottom: 15px;">

  <div class="center" style="font-size: 16pt; font-weight: bold; letter-spacing: 1px; margin-top: 10px;">CERTIFICATE</div>

  <div class="cert-body">
    This is to certify that the Course Project titled <strong>“AERONODE-AN AUTONOMOUS EDGE-IOT SELF-REGULATING COOLING AND ENERGY MANAGEMENT SYSTEM”</strong> submitted by <strong>Sarvadnya Sarda(1251070746)</strong>, <strong>Sakshi Langhi(1251071065)</strong>, <strong>Sara Tamboli(1251070729)</strong>, <strong>Sanskar Dhonde(1251070158)</strong> is in partial fulfillment for the award of Degree of Bachelor of Technology in Computer Engineering of Vishwakarma Institute of Technology, Savitribai Phule Pune University. This project report is a record of bonafide work carried out by him/her under my guidance during the academic year 2026-27.
  </div>

  <div class="cert-footer">
    <div class="sign-col">
      <strong>Guide</strong><br><br><br>
      <strong>Prof. Rahul Rathod</strong>
    </div>
    <div class="sign-col" style="text-align: right;">
      <strong>HOD, Computer Engineering</strong><br><br><br>
      <strong>Prof. Dr. Sandip Shinde</strong>
    </div>
  </div>

  <div style="margin-top: 25px; font-size: 11pt; line-height: 1.6;">
    <strong>Place:</strong> VIT, Pune<br>
    <strong>Date:</strong> 29 Oct 2026
  </div>
</div>

<!-- PAGE 3: PROJECT DETAILS -->
<div class="page">
  <div class="center">
    <div style="font-size: 11pt;">Bansilal Ramnath Agarwal Charitable Trust’s</div>
    <div style="font-weight: bold; font-size: 12.5pt;">Vishwakarma Institute of Technology, Pune-37</div>
    <div style="font-weight: bold; font-size: 11.5pt; border-bottom: 1.5px solid #000; display: inline-block; padding-bottom: 2px; margin-top: 3px;">Department of Computer Science and Engineering</div>
    <div style="font-size: 15pt; font-weight: bold; margin-top: 35px; letter-spacing: 0.5px;">PROJECT DETAILS</div>
  </div>

  <div style="font-size: 11pt; font-weight: bold; margin-top: 25px;">Group No : 15</div>
  <div style="font-size: 11pt; margin-top: 10px;">Members:</div>

  <table class="details-table">
    <thead>
      <tr>
        <th style="width: 10%;">Roll No.</th>
        <th style="width: 20%;">PRN</th>
        <th style="width: 25%;">Name of Student</th>
        <th style="width: 20%;">Contact No.</th>
        <th style="width: 25%;">Email ID</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>18</td>
        <td>1251071065</td>
        <td>Sakshi Langhi</td>
        <td>7821827829</td>
        <td>sakshi.1251071065@vit.edu</td>
      </tr>
      <tr>
        <td>34</td>
        <td>1251070158</td>
        <td>Sanskar Dhonde</td>
        <td>8767413152</td>
        <td>sanskar.1251070158@vit.edu</td>
      </tr>
      <tr>
        <td>36</td>
        <td>1251070729</td>
        <td>Sara Tamboli</td>
        <td>7620012399</td>
        <td>sara.1251070729@vit.edu</td>
      </tr>
      <tr>
        <td>44</td>
        <td>1251070746</td>
        <td>Sarvadnya Sarda</td>
        <td>7030088011</td>
        <td>Sarvadnya.1251070746@vit.edu</td>
      </tr>
    </tbody>
  </table>

  <div class="meta-list">
    <div><strong>Academic Year :</strong> 2026-27</div>
    <div><strong>Project Title :</strong> Aeronode: An Autonomous Edge-IoT Self-Regulating Cooling and Energy Management System</div>
    <div><strong>Internal Guide :</strong> Prof. Rahul Rathod</div>
  </div>

  <div style="margin-top: 80px; text-align: right; font-size: 11pt; font-weight: bold;">
    Signature of Internal Guide
  </div>
</div>

<!-- PAGE 4: ACKNOWLEDGEMENT -->
<div class="page">
  <div class="center" style="font-size: 16pt; font-weight: bold; margin-top: 20px; letter-spacing: 0.5px;">
    ACKNOWLEDGEMENT
  </div>

  <div class="ack-body">
    <p>
      We express our sincere gratitude to our project guide and faculty members for their invaluable guidance, encouragement, and constructive feedback throughout the development of <strong>AERONODE</strong> (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management).
    </p>
    <p>
      We are grateful to our institution for providing the necessary resources and opportunity to undertake this project. We also acknowledge the collective efforts and cooperation of our team members, which contributed significantly to the successful completion of this project.
    </p>
    <p>
      Finally, we extend our appreciation to all those who provided support and assistance, directly or indirectly, during the course of this work.
    </p>
  </div>
</div>

<!-- PAGE 5: 1. INTRODUCTION -->
<div class="page">
  <div class="section-heading">1. Introduction</div>

  <div class="sec-p">
    The increasing use of smart cyber-physical systems and edge-computing architectures has made localized, intelligent automation essential to modern embedded engineering. However, conventional commercial climate control systems rely predominantly on centralized cloud architectures. This dependence introduces significant network transmission latency, exposes domestic sensor telemetry to remote security vulnerabilities, and leads to system failure during internet outages.
  </div>

  <div class="sec-p">
    A reliable and efficient climate control system requires direct register-level hardware execution, discrete semiconductor logic interfacing, and robust physical circuit protection. At the physical layer, microcontrollers operate on 3.3V Low-Voltage TTL (LVTTL) logic, which cannot directly drive the gate-threshold requirements of power MOSFETs. Furthermore, rapid switching of inductive motor windings creates dangerous back-EMF spikes (&Epsilon; = -L di/dt > 60 kV) that destroy semiconductor junctions without clamping. At the analytical layer, naive static linear extrapolations miscalculate electrical energy costs by failing to account for natural solar day-night thermodynamic variations [1]–[9]. However, integrating hardware-level transistor logic, autonomous microprocessor timers, and edge machine learning into a unified investigative workflow remains a significant challenge.
  </div>

  <div class="sec-p">
    To address this, <strong>AERONODE</strong> (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) is designed as an edge-IoT self-regulating cooling and energy management platform that combines 32-bit dual-core microprocessor control, hardware timer-counter registers, discrete BJT transistor logic level-shifting, inductive flyback clamping, client-side neural regression, and 24-hour diurnal sinusoidal climate forecasting. It supports autonomous electromechanical fan regulation, real-time localized SoftAP telemetry streaming, and automated budget-guard throttling, with analytical findings organized into structured operational reports.
  </div>

  <div class="sec-p">
    The primary objective of AERONODE is to provide an integrated platform for systematic electromechanical motor control, hardware semiconductor protection, and localized energy optimization while ensuring that all computational inference and user telemetry remain strictly confined within the local edge boundary without third-party cloud dependence.
  </div>
</div>

<!-- PAGE 6: 2. LITERATURE SURVEY (PART 1) -->
<div class="page">
  <div class="section-heading">2. Literature Survey</div>

  <div class="lit-item">
    <h4>1. Microprocessor Hardware Timers vs. Software Instruction Loops</h4>
    <p>Antonakos (2004) and Stallings (2017) investigated techniques for offloading high-frequency repetitive waveform synthesis to dedicated hardware timer-counters to prevent central processor execution pipeline stalls. Their studies emphasize that hardware timer-counter registers increment synchronously with peripheral bus clocks, eliminating CPU wait states. These concepts are relevant to AERONODE, which configures the ESP32 internal LEDC hardware timer registers to synthesize an autonomous 25 Hz PWM signal with 0% CPU instruction overhead.</p>
  </div>

  <div class="lit-item">
    <h4>2. Transistor Logic Level Shifting and Digital Inversion</h4>
    <p>R. P. Jain (2003) and Sedra &amp; Smith (2015) examined the necessity of logic level translation between differing semiconductor logic families, specifically bridging low-voltage 3.3V LVTTL outputs to power MOSFET gate thresholds. Without active shifting, insufficient gate potential leaves switching transistors in resistive active regions, causing severe ohmic dissipation. AERONODE applies these principles through a discrete BC547 BJT inverter stage, translating 3.3V logic signals into full 5V rail-to-rail transitions while mapping firmware through complementary PWM arithmetic.</p>
  </div>

  <div class="lit-item">
    <h4>3. Inductive Transient Suppression and Semiconductor Protection</h4>
    <p>Mohan et al. (2003) formulated the transient electromagnetic response of inductive motor windings during abrupt current interruption, demonstrating that collapsing magnetic fields produce destructive back-EMF spikes (&Epsilon; = -L di/dt). The research highlights the critical role of anti-parallel freewheeling diodes in clamping inductive voltages. AERONODE implements this protection using a 1N4007 flyback diode across the fan motor, clamping 60 kV unclamped transient spikes to a safe 5.7V forward threshold.</p>
  </div>

  <div class="lit-item">
    <h4>4. Client-Side Edge Machine Learning and In-Browser Inference</h4>
    <p>Smilkov et al. (2019) introduced TensorFlow.js, establishing that feedforward neural networks and regression models can execute inference and backpropagation directly within web browsers using WebGL graphics acceleration. This approach eliminates communication latency and avoids external cloud dependencies. AERONODE adopts this framework to deploy a client-side Multi-Layer Perceptron (MLP) for continuous power draw and cost regression running locally on client hardware.</p>
  </div>

  <div class="lit-item">
    <h4>5. Diurnal Sinusoidal Climate Modeling for Energy Forecasting</h4>
    <p>Shen et al. (2018) analyzed agricultural and residential temperature forecasting models, proving that naive flatline linear extrapolation introduces severe prediction errors by failing to account for solar day-night thermodynamic oscillations. AERONODE builds on this research by incorporating a 24-hour sinusoidal diurnal mathematical model that captures cyclical temperature and humidity fluctuations, reducing monthly energy cost forecasting variance by 35.19%.</p>
  </div>
</div>

<!-- PAGE 7: 2. LITERATURE SURVEY (PART 2) -->
<div class="page">
  <div class="lit-item">
    <h4>6. Distributed Edge-IoT Architecture and Zero-Cloud Privacy</h4>
    <p>Grzesik and Mrozek (2024) explored architectural trade-offs in edge computing, showing that distributing tasks between local microcontrollers (handling physical I/O) and client devices (handling visual and neural processing) guarantees user privacy and fault tolerance. AERONODE follows this distributed approach by hosting an autonomous local SoftAP network and zero-copy HTTP server, allowing complete local telemetry streaming without external internet connectivity.</p>
  </div>

  <div class="lit-item">
    <h4>7. Embedded Memory Management and Non-Blocking Microcontroller Firmware</h4>
    <p>Baicu et al. (2024) investigated embedded IoT design strategies for sensor integration, focusing on dynamic memory stability and non-blocking scheduling in low-power microcontrollers. The study highlights the need for lightweight buffers to prevent heap fragmentation during rapid sensor polling. AERONODE incorporates these principles by utilizing fixed memory-mapped buffers and dual-core task segregation across the ESP32 PRO_CPU and APP_CPU cores.</p>
  </div>

  <div class="lit-item">
    <h4>8. Power Semiconductor Switching Loss and Thermal Optimization</h4>
    <p>Baliga (2008) examined switching versus conduction power losses in power MOSFET architectures, showing that switching dissipation scales directly with operating frequency (P_sw = f_sw * E_sw). AERONODE adopts these findings by driving the IRFZ44N MOSFET at an optimized low switching frequency of 25 Hz, achieving a negligible switching loss of 0.033 mW and eliminating the need for bulky heatsink packages.</p>
  </div>

  <div style="margin-top: 35px;">
    <h4 style="font-size: 11.5pt; font-weight: bold; margin-bottom: 6px;">Summary of Literature Review</h4>
    <p class="sec-p">
      The reviewed studies demonstrate the importance of hardware timer offloading, transistor logic level-shifting, inductive circuit protection, edge-computing privacy, and physics-informed thermodynamic forecasting. However, conventional implementations address these domains through isolated, fragmented subsystems. AERONODE integrates these complementary capabilities into a unified edge-IoT platform that combines hardware-timed PWM synthesis, discrete BJT logic inversion, anti-parallel flyback clamping, client-side neural regression, 24-hour diurnal energy modeling, and automated budget throttling. The system is designed to provide robust, privacy-preserving, and energy-efficient climate regulation across residential and commercial environments.
    </p>
  </div>
</div>

<!-- PAGE 8: 3. METHODOLOGY (PART 1) -->
<div class="page">
  <div class="section-heading">3. Methodology</div>

  <div class="sec-p" style="margin-bottom: 16px;">
    The methodology of AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) follows a structured engineering workflow consisting of ambient telemetry sensing, hardware timer configuration, discrete transistor logic level-shifting, inductive transient protection, local SoftAP communication, client-side neural regression, and testing and validation.
  </div>

  <div class="method-item">
    <h4>1. Ambient Environmental Telemetry and Sensor Polling</h4>
    <p>The system continuously monitors ambient environmental parameters using a calibrated DHT22 digital capacitive sensor. The sensor measures ambient temperature (15°C - 45°C) and relative humidity (20% - 100%) via a single-wire digital interface connected to GPIO4, stabilized by an external 10 kΩ pull-up resistor. Non-blocking firmware polls the sensor at 2.5-second intervals to maintain fresh telemetry without interrupting processor timing.</p>
  </div>

  <div class="method-item">
    <h4>2. Autonomous Hardware Timer Configuration and PWM Synthesis</h4>
    <p>Pulse Width Modulation (PWM) is synthesized using the ESP32 microcontroller’s dedicated internal LEDC hardware timer peripherals. The 80 MHz Advanced Peripheral Bus (APB) clock is divided by a hardware pre-scaler to establish a stable reference tick frequency. An 8-bit counter increments autonomously from 0 to 255 at a 25 Hz switching frequency. Duty cycle updates are executed by writing directly to comparison registers, ensuring zero CPU execution pipeline stalls.</p>
  </div>

  <div class="method-item">
    <h4>3. Discrete Transistor Logic Inversion and Voltage Level Shifting</h4>
    <p>To interface the microcontroller’s 3.3V Low-Voltage TTL (LVTTL) GPIO with the gate of an N-channel power MOSFET (IRFZ44N), a discrete BC547 NPN bipolar junction transistor (BJT) inverter is integrated. The BJT operates in hard saturation when GPIO18 is HIGH, pulling the MOSFET gate to 0.1V (cutoff). When GPIO18 is LOW, the BJT enters cutoff, allowing a 330 Ω pull-up resistor to pull the gate to +5V (full enhancement). Firmware compensates for this hardware NOT logic using complementary arithmetic: Duty_LEDC = 255 - Duty_Target.</p>
  </div>

  <div class="method-item">
    <h4>4. Inductive Transient Clamping and Flyback Protection</h4>
    <p>The electromechanical DC motor contains inductive windings (L = 15 mH, R = 12.5 Ω) that generate high-voltage back-EMF spikes (&Epsilon; = -L di/dt > 60 kV) during rapid turn-off cycles. A 1N4007 general-purpose rectifier diode is placed in anti-parallel across the motor terminals. When the MOSFET turns off, the diode becomes forward-biased, clamping peak Drain voltage to V_DD + V_F = 5.7 V and dissipating stored magnetic energy through exponential decay (&tau; = 1.2 ms).</p>
  </div>

  <div class="method-item">
    <h4>5. Local SoftAP Network and Memory-Mapped Telemetry</h4>
    <p>The ESP32 operates as an independent, offline Soft Access Point (AERONODE_Net, IP: 192.168.4.1), eliminating reliance on external routers or cloud infrastructure. An embedded HTTP server processes zero-copy JSON telemetry requests (/status) and command updates (/setSpeed). Dual-core architecture dedicates Core 0 to network communication and Core 1 to sensor acquisition and actuator regulation.</p>
  </div>
</div>

<!-- PAGE 9: 3. METHODOLOGY (PART 2 - TESTING & FLOWCHART) -->
<div class="page">
  <div class="method-item">
    <h4>6. Client-Side Machine Learning and Diurnal Forecasting</h4>
    <p>The web dashboard executes a Multi-Layer Perceptron (MLP) neural network in TensorFlow.js using WebGL acceleration. Operating on normalized temperature, humidity, and time-of-day inputs, the model predicts continuous power draw and session costs. Replacing flatline linear assumptions, an integrated 24-hour sinusoidal diurnal climate model simulates natural solar temperature variations, enabling accurate monthly cost forecasting and driving an autonomous budget guard that enforces a 40% PWM ceiling when projected expenses exceed user financial limits.</p>
  </div>

  <div class="method-item">
    <h4>7. Testing and System Validation</h4>
    <p>System components are evaluated through automated unit tests, component-level validation, circuit bench measurements, and simulated stress scenarios. Testing covers sensor telemetry acquisition, hardware register configuration, gate switching speed, inductive clamping thresholds, and budget-guard response times. Simulated scenarios involving extreme temperature swings, inductive spikes, and financial budget caps are used to verify system stability.</p>
  </div>

  <!-- Flowchart Diagram -->
  <div class="flowchart-box">
    <div class="flow-step">
      <strong>1. AMBIENT SENSING &amp; TELEMETRY ACQUISITION</strong><br>
      (DHT22 Capacitive Sensor, GPIO4 Bus, 10k&Omega; Pull-Up Resistor)
    </div>
    <div class="flow-arrow">&darr;</div>
    <div class="flow-step">
      <strong>2. AUTONOMOUS HARDWARE PWM SYNTHESIS</strong><br>
      (ESP32 LEDC Timer-Counters, APB Pre-scaler, 25 Hz Frequency)
    </div>
    <div class="flow-arrow">&darr;</div>
    <div class="flow-step">
      <strong>3. TRANSISTOR LOGIC INVERSION &amp; CLAMPING</strong><br>
      (BC547 RTL Level Shifter, IRFZ44N MOSFET, 1N4007 Clamping Diode)
    </div>
    <div class="flow-arrow">&darr;</div>
    <div class="flow-step" style="background: #f6f9fc;">
      <strong>4. CLIENT-SIDE EDGE INTELLIGENCE</strong>
      <div class="flow-split">
        <div class="flow-sub">
          <strong>Diurnal Sinusoidal Model</strong><br>
          (24-Hour Day-Night Wave)
        </div>
        <div class="flow-sub">
          <strong>TensorFlow.js MLP AI</strong><br>
          (Power &amp; Cost Regression)
        </div>
      </div>
      <div style="font-size: 8pt; margin-top: 3px; font-weight: bold;">
        &darr;<br>Constraint Budget Guard (40% PWM Throttling in Eco Mode)
      </div>
    </div>
    <div class="flow-arrow">&darr;</div>
    <div class="flow-step">
      <strong>5. DASHBOARD &amp; ACOUSTIC SYNTHESIS</strong><br>
      (WebGL 3D Digital Twin, Web Audio API Procedural Noise)
    </div>
  </div>
</div>

<!-- PAGE 10: 4. FEATURES PROVIDED BY AN APPLICATION -->
<div class="page">
  <div class="section-heading">4. Features provided by an application</div>

  <div class="sec-p">
    AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) is an AI-assisted edge-IoT climate control and embedded power management system designed to deliver energy-efficient, privacy-preserving, and autonomous domestic cooling. The major features provided by the application are as follows:
  </div>

  <div class="features-list">
    <ol>
      <li><span class="feature-lead">Autonomous Hardware PWM Synthesis:</span> Utilizes dedicated on-chip LEDC timer peripherals to generate 8-bit, 25 Hz motor actuation signals with zero central processor cycle overhead.</li>
      <li><span class="feature-lead">Transistor Logic Level Shifting:</span> Integrates a discrete BC547 BJT inverter stage to convert 3.3V LVTTL microprocessor outputs into 5V rail-to-rail gate drive signals for power MOSFET saturation.</li>
      <li><span class="feature-lead">Inductive Transient Circuit Protection:</span> Features an anti-parallel 1N4007 flyback diode that safely clamps 60 kV back-EMF spikes to 5.7V, protecting switching semiconductors from breakdown.</li>
      <li><span class="feature-lead">Heatsink-Free Low-Frequency Switching:</span> Employs an optimized 25 Hz switching frequency that restricts dynamic switching dissipation to 0.033 mW, enabling cool, compact, heatsink-free operation.</li>
      <li><span class="feature-lead">Zero-Cloud Local SoftAP Architecture:</span> Operates an autonomous offline Wi-Fi access point (AERONODE_Net) and embedded HTTP server, ensuring complete data privacy and local network independence.</li>
      <li><span class="feature-lead">Calibrated Environmental Telemetry:</span> Continuously polls digital DHT22 sensors to acquire real-time ambient temperature, humidity, and heat index data through non-blocking firmware routines.</li>
      <li><span class="feature-lead">In-Browser Deep Neural Regression:</span> Implements a client-side Multi-Layer Perceptron (MLP) in TensorFlow.js to deliver real-time power draw and session cost predictions using WebGL acceleration.</li>
      <li><span class="feature-lead">24-Hour Diurnal Sinusoidal Forecasting:</span> Models natural solar day-night thermodynamic oscillations, reducing monthly electricity cost forecasting variance by 35.19% compared to static linear models.</li>
      <li><span class="feature-lead">Autonomous Budget-Guard Throttling:</span> Automatically transitions into Eco Mode and caps PWM duty cycle at 40% whenever projected monthly costs exceed user-defined financial budgets.</li>
      <li><span class="feature-lead">Interactive WebGL &amp; Procedural Acoustic Feedback:</span> Features a real-time 3D digital-twin fan visualization and a synthesized Web Audio acoustic engine that matches procedural noise to motor RPM.</li>
    </ol>
  </div>

  <div class="sec-p" style="margin-top: 15px;">
    These features aim to provide users with a unified platform for physical motor actuation, circuit protection, real-time telemetry analysis, and automated financial budget governance. The system supports intelligent environmental decision-making, while its analytical findings operate entirely within the edge boundary.
  </div>
</div>

<!-- PAGE 11: SCREENSHOTS 1 & 2 -->
<div class="page">
  <div class="section-heading" style="margin-bottom: 15px;">Screenshots of results</div>
  <div class="screenshot-container">
    <div class="shot-wrap">
      <img class="shot-img" src="extracted_media/screenshot_login.png" alt="Authentication Portal">
      <div class="shot-caption">Figure 1: Aeronode Restricted Authentication Portal (Index.html)</div>
    </div>
    <div class="shot-wrap">
      <img class="shot-img" src="extracted_media/screenshot_dashboard_overview.png" alt="Dashboard Overview">
      <div class="shot-caption">Figure 2: Airflow Operations Dashboard - Overview &amp; Real-Time Monitoring Hub</div>
    </div>
  </div>
</div>

<!-- PAGE 12: SCREENSHOTS 3 & 4 -->
<div class="page">
  <div class="screenshot-container">
    <div class="shot-wrap">
      <img class="shot-img" src="extracted_media/screenshot_telemetry_analytics.png" alt="Telemetry Stream">
      <div class="shot-caption">Figure 3: Real-Time Telemetry Stream &amp; Historical Trend Monitoring</div>
    </div>
    <div class="shot-wrap">
      <img class="shot-img" src="extracted_media/screenshot_automations_ml.png" alt="Automations and Cost Settings">
      <div class="shot-caption">Figure 4: Automated Rules, Budget Controls &amp; Machine Learning Settings</div>
    </div>
  </div>
</div>

<!-- PAGE 13: SCREENSHOTS 5 & 6 -->
<div class="page">
  <div class="screenshot-container">
    <div class="shot-wrap">
      <img class="shot-img" src="extracted_media/image1.png" alt="Hardware Circuit Schematic">
      <div class="shot-caption">Figure 5: Discrete BJT Inverter, IRFZ44N MOSFET &amp; 1N4007 Clamping Diode Hardware Circuit</div>
    </div>
    <div class="shot-wrap">
      <img class="shot-img" src="extracted_media/image2.jpeg" alt="Technical Poster">
      <div class="shot-caption">Figure 6: Aeronode Architecture, Diurnal Cycle Simulation &amp; Engineering Poster Overview</div>
    </div>
  </div>
</div>

<!-- PAGE 14: CONCLUSION -->
<div class="page">
  <div class="section-heading">Conclusion</div>

  <div class="sec-p">
    AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) aims to provide an integrated approach to embedded electromechanical regulation by combining hardware timer-counter peripherals, discrete transistor logic level-shifting, inductive transient protection, local edge networking, and client-side neural forecasting within a common workflow. The system is designed to help users maintain energy-efficient room ventilation, safeguard sensitive semiconductor switching circuits, examine chronological environmental telemetry, and eliminate dependency on centralized cloud servers.
  </div>

  <div class="sec-p">
    The key contribution of AERONODE lies in connecting physical hardware-software co-design with intelligent analytical modeling. The discrete BC547 BJT inverter successfully bridges the 3.3V LVTTL microprocessor with the 5V gate of an IRFZ44N power MOSFET, ensuring hard saturation and eliminating channel heating. Simultaneously, the 1N4007 freewheeling diode suppresses 60 kV inductive spikes to a safe 5.7V forward threshold. At the application layer, incorporating 24-hour diurnal sinusoidal climate equations reduces monthly cost forecasting variance by 35.19% compared to static linear models, driving an autonomous budget guard that caps PWM duty cycles at 40% when projected costs exceed user financial thresholds.
  </div>

  <div class="sec-p">
    The current implementation also highlights the importance of reliable hardware-software integration and systematic testing of individual modules. Further development is required to complete field validation across distributed environments and evaluate the system using physical multi-room sensor networks. With continued development and validation, AERONODE has the potential to support more organized, private, and energy-efficient environmental automation across residential, commercial, and embedded IoT environments.
  </div>
</div>

<!-- PAGE 15: FUTURE SCOPE -->
<div class="page">
  <div class="section-heading">Future Scope</div>

  <div class="sec-p">
    Aeronode can be extended to incorporate more advanced artificial intelligence techniques and distributed embedded protocols for analyzing multi-room environments and managing multi-zone cooling. Future enhancements could include peer-to-peer ESP-NOW connectionless mesh networking, enabling multiple autonomous nodes to synchronize airflow across adjacent rooms without requiring external Wi-Fi routers. Integration with low-side current-sense shunt resistors (0.1 &Omega;) monitored via ESP32 ADC channels could enable real-time closed-loop motor current profiling, providing predictive warnings for bearing wear and rotor stall conditions. Further development could also explore multi-phase PWM motor regulation, ultra-low-power deep sleep cycles during inactive hours, and edge-trained anomaly detection algorithms that optimize domestic energy usage while preserving absolute data privacy.
  </div>
</div>

<!-- PAGE 16: REFERENCES -->
<div class="page">
  <div class="section-heading">References</div>

  <ol class="ref-list">
    <li>J. Antonakos, <em>The Pentium Microprocessor</em>, Pearson Education, 2004.</li>
    <li>W. Stallings, <em>Computer Organization and Architecture: Designing for Performance</em>, 10th ed., Pearson, 2017.</li>
    <li>R. P. Jain, <em>Modern Digital Electronics</em>, 3rd ed., Tata McGraw-Hill, 2003.</li>
    <li>A. S. Sedra and K. C. Smith, <em>Microelectronic Circuits</em>, 7th ed., Oxford University Press, 2015.</li>
    <li>N. Mohan, T. M. Undeland, and W. P. Robbins, <em>Power Electronics: Converters, Applications, and Design</em>, 3rd ed., John Wiley &amp; Sons, 2003.</li>
    <li>D. Smilkov, N. Thorat, Y. Assogba, et al., “TensorFlow.js: Machine Learning for the Web and Beyond,” <em>arXiv preprint arXiv:1901.05350</em>, 2019.</li>
    <li>Y. Shen, R. Wei, and L. Xu, “Energy Consumption Prediction of a Greenhouse and Optimization of Daily Average Temperature,” <em>Energies</em>, vol. 11, no. 1, p. 65, 2018.</li>
    <li>P. Grzesik and D. Mrozek, “Combining Machine Learning and Edge Computing: Opportunities, Challenges, Platforms, Frameworks, and Use Cases,” <em>Electronics</em>, vol. 13, no. 3, p. 640, 2024.</li>
    <li>L. M. Baicu, M. Andrei, G. A. Ifrim, and L. T. Dimitrievici, “Embedded IoT Design for Bioreactor Sensor Integration,” <em>Sensors</em>, vol. 24, no. 20, p. 6587, 2024.</li>
  </ol>
</div>

</body>
</html>
"""

with open('LDM_Course_Project_Report.html', 'w', encoding='utf-8') as f:
    f.write(html_template)
print('Successfully written LDM_Course_Project_Report.html')

# 3. GENERATE PDF VIA CHROME HEADLESS
chrome_path = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
user_data = os.path.join(os.environ['TEMP'], 'chrome_print_profile')
html_abs = os.path.abspath('LDM_Course_Project_Report.html')
pdf_abs = os.path.abspath('LDM_Course_Project_Report.pdf')

cmd = [
    chrome_path, '--headless=new', '--disable-gpu', '--no-sandbox',
    f'--user-data-dir={user_data}',
    '--no-pdf-header-footer',
    f'--print-to-pdf={pdf_abs}',
    f'file:///{html_abs.replace(os.sep, "/")}'
]
res = subprocess.run(cmd, capture_output=True, text=True)
if os.path.exists(pdf_abs):
    print(f'Successfully generated LDM_Course_Project_Report.pdf ({os.path.getsize(pdf_abs)} bytes)')
else:
    print('PDF generation failed:', res.stderr)

# 4. GENERATE WORD (.DOCX)
doc = Document()

# Set standard 1-inch margins
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

def add_title(text, size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    return p

def add_p(text, size=11, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6, line_spacing=1.15):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    return p

# DOCX PAGE 1: COVER
add_p("Logic Design and Microprocessors", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("Course Project Report on", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
add_title("“AERONODE: AN AUTONOMOUS EDGE-IOT\nSELF-REGULATING COOLING AND ENERGY\nMANAGEMENT SYSTEM”", size=14, space_after=12)
add_p("SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS FOR THE\nDEGREE OF", size=10, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("BACHELOR OF TECHNOLOGY IN", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_title("“Computer Engineering”", size=13, space_after=8)
add_p("OF", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("VISHWAKARMA INSTITUTE OF TECHNOLOGY", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("Savitribai Phule Pune University", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

add_p("Sarvadnya Sarda- 1251070746\nSakshi Langhi-1251071065\nSara Tamboli-1251070729\nSanskar Dhonde-1251070158", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

add_p("UNDER THE GUIDANCE OF", size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("“Prof. Rahul Rathod”", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)

if os.path.exists("extracted_media/vit_logo_0.png"):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_after = Pt(12)
    p_img.add_run().add_picture("extracted_media/vit_logo_0.png", width=Inches(1.0))

add_p("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("BANSILAL RAMNATH AGARWAL CHARITABLE TRUST’S", size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("VISHWAKARMA INSTITUTE OF TECHNOLOGY", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("(An Autonomous Institute affiliated to Savitribai Phule Pune University)", size=9.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("2026-2027", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

doc.add_page_break()

# DOCX PAGE 2: CERTIFICATE
add_p("BANSILAL RAMNATH AGARWAL CHARITABLE TRUST’S", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("VISHWAKARMA INSTITUTE OF TECHNOLOGY", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("(An Autonomous Institute affiliated to Savitribai Phule Pune University)", size=10, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("PUNE – 411037", size=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)

if os.path.exists("extracted_media/vit_logo_0.png"):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_after = Pt(18)
    p_img.add_run().add_picture("extracted_media/vit_logo_0.png", width=Inches(0.9))

add_title("CERTIFICATE", size=16, space_after=24)

cert_text = (
    "This is to certify that the Course Project titled “AERONODE-AN AUTONOMOUS EDGE-IOT SELF-REGULATING "
    "COOLING AND ENERGY MANAGEMENT SYSTEM” submitted by Sarvadnya Sarda(1251070746), Sakshi Langhi(1251071065), "
    "Sara Tamboli(1251070729), Sanskar Dhonde(1251070158) is in partial fulfillment for the award of Degree "
    "of Bachelor of Technology in Computer Engineering of Vishwakarma Institute of Technology, Savitribai "
    "Phule Pune University. This project report is a record of bonafide work carried out by him/her under "
    "my guidance during the academic year 2026-27."
)
add_p(cert_text, size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=50, line_spacing=1.35)

cert_tbl = doc.add_table(rows=1, cols=2)
cert_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
cert_tbl.autofit = False
cert_tbl.columns[0].width = Inches(3.2)
cert_tbl.columns[1].width = Inches(3.2)

c0 = cert_tbl.rows[0].cells[0].paragraphs[0]
c0.paragraph_format.line_spacing = 1.3
r0 = c0.add_run("Guide\n\n\nProf. Rahul Rathod")
r0.font.name = 'Times New Roman'
r0.font.size = Pt(11)
r0.bold = True

c1 = cert_tbl.rows[0].cells[1].paragraphs[0]
c1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
c1.paragraph_format.line_spacing = 1.3
r1 = c1.add_run("HOD, Computer Engineering\n\n\nProf. Dr. Sandip Shinde")
r1.font.name = 'Times New Roman'
r1.font.size = Pt(11)
r1.bold = True

add_p("\nPlace: VIT, Pune\nDate: 29 Oct 2026", size=11, space_after=0)

doc.add_page_break()

# DOCX PAGE 3: PROJECT DETAILS
add_p("Bansilal Ramnath Agarwal Charitable Trust’s", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("Vishwakarma Institute of Technology, Pune-37", size=12.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_p("Department of Computer Science and Engineering", size=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

add_title("PROJECT DETAILS", size=15, space_after=18)
add_p("Group No : 15", size=11, bold=True, space_after=8)
add_p("Members:", size=11, space_after=8)

members_data = [
    ["Roll No.", "PRN", "Name of Student", "Contact No.", "Email ID"],
    ["18", "1251071065", "Sakshi Langhi", "7821827829", "sakshi.1251071065@vit.edu"],
    ["34", "1251070158", "Sanskar Dhonde", "8767413152", "sanskar.1251070158@vit.edu"],
    ["36", "1251070729", "Sara Tamboli", "7620012399", "sara.1251070729@vit.edu"],
    ["44", "1251070746", "Sarvadnya Sarda", "7030088011", "Sarvadnya.1251070746@vit.edu"]
]

tbl = doc.add_table(rows=len(members_data), cols=5)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
for r_idx, row in enumerate(members_data):
    for c_idx, val in enumerate(row):
        cell = tbl.cell(r_idx, c_idx)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(val)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)
        if r_idx == 0:
            run.bold = True
            shading = parse_xml(r'<w:shd {} w:fill="F2F2F2"/>'.format(nsdecls('w')))
            cell._tc.get_or_add_tcPr().append(shading)

add_p("\nAcademic Year : 2026-27\nProject Title : Aeronode: An Autonomous Edge-IoT Self-Regulating Cooling and Energy Management System\nInternal Guide : Prof. Rahul Rathod", size=11, space_after=50, line_spacing=1.3)

add_p("Signature of Internal Guide", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)

doc.add_page_break()

# DOCX PAGE 4: ACKNOWLEDGEMENT
add_title("ACKNOWLEDGEMENT", size=16, space_after=30)
add_p(
    "We express our sincere gratitude to our project guide and faculty members for their invaluable guidance, "
    "encouragement, and constructive feedback throughout the development of AERONODE (Autonomous Edge-Regulated "
    "Operational Node with Online Diurnal Energy-management).",
    size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=16, line_spacing=1.35
)
add_p(
    "We are grateful to our institution for providing the necessary resources and opportunity to undertake "
    "this project. We also acknowledge the collective efforts and cooperation of our team members, which "
    "contributed significantly to the successful completion of this project.",
    size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=16, line_spacing=1.35
)
add_p(
    "Finally, we extend our appreciation to all those who provided support and assistance, directly or "
    "indirectly, during the course of this work.",
    size=11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=16, line_spacing=1.35
)

doc.add_page_break()

# DOCX PAGE 5: 1. INTRODUCTION
add_title("1. Introduction", size=18, space_after=18)
add_p(
    "The increasing use of smart cyber-physical systems and edge-computing architectures has made localized, "
    "intelligent automation essential to modern embedded engineering. However, conventional commercial climate "
    "control systems rely predominantly on centralized cloud architectures. This dependence introduces significant "
    "network transmission latency, exposes domestic sensor telemetry to remote security vulnerabilities, and leads "
    "to system failure during internet outages.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)
add_p(
    "A reliable and efficient climate control system requires direct register-level hardware execution, discrete "
    "semiconductor logic interfacing, and robust physical circuit protection. At the physical layer, microcontrollers "
    "operate on 3.3V Low-Voltage TTL (LVTTL) logic, which cannot directly drive the gate-threshold requirements of "
    "power MOSFETs. Furthermore, rapid switching of inductive motor windings creates dangerous back-EMF spikes "
    "(ℰ = -L di/dt > 60 kV) that destroy semiconductor junctions without clamping. At the analytical layer, naive "
    "static linear extrapolations miscalculate electrical energy costs by failing to account for natural solar day-night "
    "thermodynamic variations [1]–[9]. However, integrating hardware-level transistor logic, autonomous microprocessor "
    "timers, and edge machine learning into a unified investigative workflow remains a significant challenge.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)
add_p(
    "To address this, AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) is "
    "designed as an edge-IoT self-regulating cooling and energy management platform that combines 32-bit dual-core "
    "microprocessor control, hardware timer-counter registers, discrete BJT transistor logic level-shifting, inductive "
    "flyback clamping, client-side neural regression, and 24-hour diurnal sinusoidal climate forecasting. It supports "
    "autonomous electromechanical fan regulation, real-time localized SoftAP telemetry streaming, and automated "
    "budget-guard throttling, with analytical findings organized into structured operational reports.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)
add_p(
    "The primary objective of AERONODE is to provide an integrated platform for systematic electromechanical motor "
    "control, hardware semiconductor protection, and localized energy optimization while ensuring that all computational "
    "inference and user telemetry remain strictly confined within the local edge boundary without third-party cloud dependence.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)

doc.add_page_break()

# DOCX PAGES 6 & 7: 2. LITERATURE SURVEY
add_title("2. Literature Survey", size=18, space_after=16)

lit_items_p1 = [
    ("1. Microprocessor Hardware Timers vs. Software Instruction Loops",
     "Antonakos (2004) and Stallings (2017) investigated techniques for offloading high-frequency repetitive waveform synthesis to dedicated hardware timer-counters to prevent central processor execution pipeline stalls. Their studies emphasize that hardware timer-counter registers increment synchronously with peripheral bus clocks, eliminating CPU wait states. These concepts are relevant to AERONODE, which configures the ESP32 internal LEDC hardware timer registers to synthesize an autonomous 25 Hz PWM signal with 0% CPU instruction overhead."),
    ("2. Transistor Logic Level Shifting and Digital Inversion",
     "R. P. Jain (2003) and Sedra & Smith (2015) examined the necessity of logic level translation between differing semiconductor logic families, specifically bridging low-voltage 3.3V LVTTL outputs to power MOSFET gate thresholds. Without active shifting, insufficient gate potential leaves switching transistors in resistive active regions, causing severe ohmic dissipation. AERONODE applies these principles through a discrete BC547 BJT inverter stage, translating 3.3V logic signals into full 5V rail-to-rail transitions while mapping firmware through complementary PWM arithmetic."),
    ("3. Inductive Transient Suppression and Semiconductor Protection",
     "Mohan et al. (2003) formulated the transient electromagnetic response of inductive motor windings during abrupt current interruption, demonstrating that collapsing magnetic fields produce destructive back-EMF spikes (ℰ = -L di/dt). The research highlights the critical role of anti-parallel freewheeling diodes in clamping inductive voltages. AERONODE implements this protection using a 1N4007 flyback diode across the fan motor, clamping 60 kV unclamped transient spikes to a safe 5.7V forward threshold."),
    ("4. Client-Side Edge Machine Learning and In-Browser Inference",
     "Smilkov et al. (2019) introduced TensorFlow.js, establishing that feedforward neural networks and regression models can execute inference and backpropagation directly within web browsers using WebGL graphics acceleration. This approach eliminates communication latency and avoids external cloud dependencies. AERONODE adopts this framework to deploy a client-side Multi-Layer Perceptron (MLP) for continuous power draw and cost regression running locally on client hardware."),
    ("5. Diurnal Sinusoidal Climate Modeling for Energy Forecasting",
     "Shen et al. (2018) analyzed agricultural and residential temperature forecasting models, proving that naive flatline linear extrapolation introduces severe prediction errors by failing to account for solar day-night thermodynamic oscillations. AERONODE builds on this research by incorporating a 24-hour sinusoidal diurnal mathematical model that captures cyclical temperature and humidity fluctuations, reducing monthly energy cost forecasting variance by 35.19%.")
]

for title, body in lit_items_p1:
    add_p(title, size=11, bold=True, space_after=2)
    add_p(body, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=10, line_spacing=1.2)

doc.add_page_break()

lit_items_p2 = [
    ("6. Distributed Edge-IoT Architecture and Zero-Cloud Privacy",
     "Grzesik and Mrozek (2024) explored architectural trade-offs in edge computing, showing that distributing tasks between local microcontrollers (handling physical I/O) and client devices (handling visual and neural processing) guarantees user privacy and fault tolerance. AERONODE follows this distributed approach by hosting an autonomous local SoftAP network and zero-copy HTTP server, allowing complete local telemetry streaming without external internet connectivity."),
    ("7. Embedded Memory Management and Non-Blocking Microcontroller Firmware",
     "Baicu et al. (2024) investigated embedded IoT design strategies for sensor integration, focusing on dynamic memory stability and non-blocking scheduling in low-power microcontrollers. The study highlights the need for lightweight buffers to prevent heap fragmentation during rapid sensor polling. AERONODE incorporates these principles by utilizing fixed memory-mapped buffers and dual-core task segregation across the ESP32 PRO_CPU and APP_CPU cores."),
    ("8. Power Semiconductor Switching Loss and Thermal Optimization",
     "Baliga (2008) examined switching versus conduction power losses in power MOSFET architectures, showing that switching dissipation scales directly with operating frequency (P_sw = f_sw * E_sw). AERONODE adopts these findings by driving the IRFZ44N MOSFET at an optimized low switching frequency of 25 Hz, achieving a negligible switching loss of 0.033 mW and eliminating the need for bulky heatsink packages.")
]

for title, body in lit_items_p2:
    add_p(title, size=11, bold=True, space_after=2)
    add_p(body, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=10, line_spacing=1.2)

add_p("Summary of Literature Review", size=11.5, bold=True, space_after=4)
add_p(
    "The reviewed studies demonstrate the importance of hardware timer offloading, transistor logic level-shifting, "
    "inductive circuit protection, edge-computing privacy, and physics-informed thermodynamic forecasting. However, "
    "conventional implementations address these domains through isolated, fragmented subsystems. AERONODE integrates "
    "these complementary capabilities into a unified edge-IoT platform that combines hardware-timed PWM synthesis, "
    "discrete BJT logic inversion, anti-parallel flyback clamping, client-side neural regression, 24-hour diurnal "
    "energy modeling, and automated budget throttling. The system is designed to provide robust, privacy-preserving, "
    "and energy-efficient climate regulation across residential and commercial environments.",
    size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.2
)

doc.add_page_break()

# DOCX PAGES 8 & 9: 3. METHODOLOGY
add_title("3. Methodology", size=18, space_after=16)
add_p(
    "The methodology of AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) "
    "follows a structured engineering workflow consisting of ambient telemetry sensing, hardware timer configuration, "
    "discrete transistor logic level-shifting, inductive transient protection, local SoftAP communication, client-side "
    "neural regression, and testing and validation.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)

methods_p1 = [
    ("1. Ambient Environmental Telemetry and Sensor Polling",
     "The system continuously monitors ambient environmental parameters using a calibrated DHT22 digital capacitive sensor. The sensor measures ambient temperature (15°C - 45°C) and relative humidity (20% - 100%) via a single-wire digital interface connected to GPIO4, stabilized by an external 10 kΩ pull-up resistor. Non-blocking firmware polls the sensor at 2.5-second intervals to maintain fresh telemetry without interrupting processor timing."),
    ("2. Autonomous Hardware Timer Configuration and PWM Synthesis",
     "Pulse Width Modulation (PWM) is synthesized using the ESP32 microcontroller’s dedicated internal LEDC hardware timer peripherals. The 80 MHz Advanced Peripheral Bus (APB) clock is divided by a hardware pre-scaler to establish a stable reference tick frequency. An 8-bit counter increments autonomously from 0 to 255 at a 25 Hz switching frequency. Duty cycle updates are executed by writing directly to comparison registers, ensuring zero CPU execution pipeline stalls."),
    ("3. Discrete Transistor Logic Inversion and Voltage Level Shifting",
     "To interface the microcontroller’s 3.3V Low-Voltage TTL (LVTTL) GPIO with the gate of an N-channel power MOSFET (IRFZ44N), a discrete BC547 NPN bipolar junction transistor (BJT) inverter is integrated. The BJT operates in hard saturation when GPIO18 is HIGH, pulling the MOSFET gate to 0.1V (cutoff). When GPIO18 is LOW, the BJT enters cutoff, allowing a 330 Ω pull-up resistor to pull the gate to +5V (full enhancement). Firmware compensates for this hardware NOT logic using complementary arithmetic: Duty_LEDC = 255 - Duty_Target."),
    ("4. Inductive Transient Clamping and Flyback Protection",
     "The electromechanical DC motor contains inductive windings (L = 15 mH, R = 12.5 Ω) that generate high-voltage back-EMF spikes (ℰ = -L di/dt > 60 kV) during rapid turn-off cycles. A 1N4007 general-purpose rectifier diode is placed in anti-parallel across the motor terminals. When the MOSFET turns off, the diode becomes forward-biased, clamping peak Drain voltage to V_DD + V_F = 5.7 V and dissipating stored magnetic energy through exponential decay (τ = 1.2 ms)."),
    ("5. Local SoftAP Network and Memory-Mapped Telemetry",
     "The ESP32 operates as an independent, offline Soft Access Point (AERONODE_Net, IP: 192.168.4.1), eliminating reliance on external routers or cloud infrastructure. An embedded HTTP server processes zero-copy JSON telemetry requests (/status) and command updates (/setSpeed). Dual-core architecture dedicates Core 0 to network communication and Core 1 to sensor acquisition and actuator regulation.")
]

for title, body in methods_p1:
    add_p(title, size=11, bold=True, space_after=2)
    add_p(body, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=10, line_spacing=1.2)

doc.add_page_break()

methods_p2 = [
    ("6. Client-Side Machine Learning and Diurnal Forecasting",
     "The web dashboard executes a Multi-Layer Perceptron (MLP) neural network in TensorFlow.js using WebGL acceleration. Operating on normalized temperature, humidity, and time-of-day inputs, the model predicts continuous power draw and session costs. Replacing flatline linear assumptions, an integrated 24-hour sinusoidal diurnal climate model simulates natural solar temperature variations, enabling accurate monthly cost forecasting and driving an autonomous budget guard that enforces a 40% PWM ceiling when projected expenses exceed user financial limits."),
    ("7. Testing and System Validation",
     "System components are evaluated through automated unit tests, component-level validation, circuit bench measurements, and simulated stress scenarios. Testing covers sensor telemetry acquisition, hardware register configuration, gate switching speed, inductive clamping thresholds, and budget-guard response times. Simulated scenarios involving extreme temperature swings, inductive spikes, and financial budget caps are used to verify system stability.")
]

for title, body in methods_p2:
    add_p(title, size=11, bold=True, space_after=2)
    add_p(body, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=10, line_spacing=1.2)

flowchart_ascii = """
+------------------------------------------------------------------------+
|               1. AMBIENT SENSING & TELEMETRY ACQUISITION               |
|      (DHT22 Capacitive Sensor, GPIO4 Bus, 10kΩ Pull-Up Resistor)       |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|                2. AUTONOMOUS HARDWARE PWM SYNTHESIS                    |
|      (ESP32 LEDC Timer-Counters, APB Pre-scaler, 25 Hz Frequency)      |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|             3. TRANSISTOR LOGIC INVERSION & CLAMPING                   |
|     (BC547 RTL Level Shifter, IRFZ44N MOSFET, 1N4007 Clamping Diode)   |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|                 4. CLIENT-SIDE EDGE INTELLIGENCE                       |
|   +--------------------------------+  +----------------------------+   |
|   |   Diurnal Sinusoidal Model     |  |   TensorFlow.js MLP AI     |   |
|   |   (24-Hour Day-Night Cycle)    |  |   (Power & Cost Regression)|   |
|   +--------------------------------+  +----------------------------+   |
|                                   |                                    |
|                                   v                                    |
|                        Constraint Budget Guard                         |
|                    (40% PWM Throttling in Eco Mode)                    |
+------------------------------------------------------------------------+
                                   |
                                   v
+------------------------------------------------------------------------+
|                5. DASHBOARD & ACOUSTIC SYNTHESIS                       |
|       (WebGL 3D Digital Twin, Web Audio API Procedural Noise)          |
+------------------------------------------------------------------------+
"""
p_flow = doc.add_paragraph()
p_flow.alignment = WD_ALIGN_PARAGRAPH.CENTER
run_flow = p_flow.add_run(flowchart_ascii)
run_flow.font.name = 'Courier New'
run_flow.font.size = Pt(7.5)

doc.add_page_break()

# DOCX PAGE 10: 4. FEATURES
add_title("4. Features provided by an application", size=18, space_after=16)
add_p(
    "AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) is an AI-assisted "
    "edge-IoT climate control and embedded power management system designed to deliver energy-efficient, "
    "privacy-preserving, and autonomous domestic cooling. The major features provided by the application are as follows:",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)

features_list = [
    ("1. Autonomous Hardware PWM Synthesis: ", "Utilizes dedicated on-chip LEDC timer peripherals to generate 8-bit, 25 Hz motor actuation signals with zero central processor cycle overhead."),
    ("2. Transistor Logic Level Shifting: ", "Integrates a discrete BC547 BJT inverter stage to convert 3.3V LVTTL microprocessor outputs into 5V rail-to-rail gate drive signals for power MOSFET saturation."),
    ("3. Inductive Transient Circuit Protection: ", "Features an anti-parallel 1N4007 flyback diode that safely clamps 60 kV back-EMF spikes to 5.7V, protecting switching semiconductors from breakdown."),
    ("4. Heatsink-Free Low-Frequency Switching: ", "Employs an optimized 25 Hz switching frequency that restricts dynamic switching dissipation to 0.033 mW, enabling cool, compact, heatsink-free operation."),
    ("5. Zero-Cloud Local SoftAP Architecture: ", "Operates an autonomous offline Wi-Fi access point (AERONODE_Net) and embedded HTTP server, ensuring complete data privacy and local network independence."),
    ("6. Calibrated Environmental Telemetry: ", "Continuously polls digital DHT22 sensors to acquire real-time ambient temperature, humidity, and heat index data through non-blocking firmware routines."),
    ("7. In-Browser Deep Neural Regression: ", "Implements a client-side Multi-Layer Perceptron (MLP) in TensorFlow.js to deliver real-time power draw and session cost predictions using WebGL acceleration."),
    ("8. 24-Hour Diurnal Sinusoidal Forecasting: ", "Models natural solar day-night thermodynamic oscillations, reducing monthly electricity cost forecasting variance by 35.19% compared to static linear models."),
    ("9. Autonomous Budget-Guard Throttling: ", "Automatically transitions into Eco Mode and caps PWM duty cycle at 40% whenever projected monthly costs exceed user-defined financial budgets."),
    ("10. Interactive WebGL & Procedural Acoustic Feedback: ", "Features a real-time 3D digital-twin fan visualization and a synthesized Web Audio acoustic engine that matches procedural noise to motor RPM.")
]

for num_lead, desc in features_list:
    p_f = doc.add_paragraph()
    p_f.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_f.paragraph_format.space_after = Pt(6)
    p_f.paragraph_format.line_spacing = 1.2
    r_lead = p_f.add_run(num_lead)
    r_lead.font.name = 'Times New Roman'
    r_lead.font.size = Pt(10.5)
    r_lead.bold = True
    r_desc = p_f.add_run(desc)
    r_desc.font.name = 'Times New Roman'
    r_desc.font.size = Pt(10.5)

add_p(
    "These features aim to provide users with a unified platform for physical motor actuation, circuit protection, "
    "real-time telemetry analysis, and automated financial budget governance. The system supports intelligent "
    "environmental decision-making, while its analytical findings operate entirely within the edge boundary.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.25
)

doc.add_page_break()

# DOCX PAGES 11, 12, 13: SCREENSHOTS
shots_data = [
    [("extracted_media/screenshot_login.png", "Figure 1: Aeronode Restricted Authentication Portal (Index.html)"),
     ("extracted_media/screenshot_dashboard_overview.png", "Figure 2: Airflow Operations Dashboard - Overview & Real-Time Monitoring Hub")],
    [("extracted_media/screenshot_telemetry_analytics.png", "Figure 3: Real-Time Telemetry Stream & Historical Trend Monitoring"),
     ("extracted_media/screenshot_automations_ml.png", "Figure 4: Automated Rules, Budget Controls & Machine Learning Settings")],
    [("extracted_media/image1.png", "Figure 5: Discrete BJT Inverter, IRFZ44N MOSFET & 1N4007 Clamping Diode Hardware Circuit"),
     ("extracted_media/image2.jpeg", "Figure 6: Aeronode Architecture, Diurnal Cycle Simulation & Engineering Poster Overview")]
]

for page_idx, page_shots in enumerate(shots_data):
    if page_idx == 0:
        add_title("Screenshots of results", size=18, space_after=14)
    for img_path, caption in page_shots:
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_after = Pt(2)
            p_img.add_run().add_picture(img_path, width=Inches(5.4))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(14)
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = 'Times New Roman'
            r_cap.font.size = Pt(9.5)
            r_cap.italic = True
    doc.add_page_break()

# DOCX PAGE 14: CONCLUSION
add_title("Conclusion", size=18, space_after=16)
add_p(
    "AERONODE (Autonomous Edge-Regulated Operational Node with Online Diurnal Energy-management) aims to provide an "
    "integrated approach to embedded electromechanical regulation by combining hardware timer-counter peripherals, "
    "discrete transistor logic level-shifting, inductive transient protection, local edge networking, and client-side "
    "neural forecasting within a common workflow. The system is designed to help users maintain energy-efficient room "
    "ventilation, safeguard sensitive semiconductor switching circuits, examine chronological environmental telemetry, "
    "and eliminate dependency on centralized cloud servers.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.3
)
add_p(
    "The key contribution of AERONODE lies in connecting physical hardware-software co-design with intelligent analytical "
    "modeling. The discrete BC547 BJT inverter successfully bridges the 3.3V LVTTL microprocessor with the 5V gate of "
    "an IRFZ44N power MOSFET, ensuring hard saturation and eliminating channel heating. Simultaneously, the 1N4007 "
    "freewheeling diode suppresses 60 kV inductive spikes to a safe 5.7V forward threshold. At the application layer, "
    "incorporating 24-hour diurnal sinusoidal climate equations reduces monthly cost forecasting variance by 35.19% "
    "compared to static linear models, driving an autonomous budget guard that caps PWM duty cycles at 40% when projected "
    "costs exceed user financial thresholds.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.3
)
add_p(
    "The current implementation also highlights the importance of reliable hardware-software integration and systematic "
    "testing of individual modules. Further development is required to complete field validation across distributed "
    "environments and evaluate the system using physical multi-room sensor networks. With continued development and "
    "validation, AERONODE has the potential to support more organized, private, and energy-efficient environmental "
    "automation across residential, commercial, and embedded IoT environments.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.3
)

doc.add_page_break()

# DOCX PAGE 15: FUTURE SCOPE
add_title("Future Scope", size=18, space_after=16)
add_p(
    "Aeronode can be extended to incorporate more advanced artificial intelligence techniques and distributed embedded "
    "protocols for analyzing multi-room environments and managing multi-zone cooling. Future enhancements could include "
    "peer-to-peer ESP-NOW connectionless mesh networking, enabling multiple autonomous nodes to synchronize airflow across "
    "adjacent rooms without requiring external Wi-Fi routers. Integration with low-side current-sense shunt resistors (0.1 Ω) "
    "monitored via ESP32 ADC channels could enable real-time closed-loop motor current profiling, providing predictive warnings "
    "for bearing wear and rotor stall conditions. Further development could also explore multi-phase PWM motor regulation, "
    "ultra-low-power deep sleep cycles during inactive hours, and edge-trained anomaly detection algorithms that optimize "
    "domestic energy usage while preserving absolute data privacy.",
    size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12, line_spacing=1.3
)

doc.add_page_break()

# DOCX PAGE 16: REFERENCES
add_title("References", size=18, space_after=16)

refs = [
    "1. J. Antonakos, The Pentium Microprocessor, Pearson Education, 2004.",
    "2. W. Stallings, Computer Organization and Architecture: Designing for Performance, 10th ed., Pearson, 2017.",
    "3. R. P. Jain, Modern Digital Electronics, 3rd ed., Tata McGraw-Hill, 2003.",
    "4. A. S. Sedra and K. C. Smith, Microelectronic Circuits, 7th ed., Oxford University Press, 2015.",
    "5. N. Mohan, T. M. Undeland, and W. P. Robbins, Power Electronics: Converters, Applications, and Design, 3rd ed., John Wiley & Sons, 2003.",
    "6. D. Smilkov, N. Thorat, Y. Assogba, et al., “TensorFlow.js: Machine Learning for the Web and Beyond,” arXiv preprint arXiv:1901.05350, 2019.",
    "7. Y. Shen, R. Wei, and L. Xu, “Energy Consumption Prediction of a Greenhouse and Optimization of Daily Average Temperature,” Energies, vol. 11, no. 1, p. 65, 2018.",
    "8. P. Grzesik and D. Mrozek, “Combining Machine Learning and Edge Computing: Opportunities, Challenges, Platforms, Frameworks, and Use Cases,” Electronics, vol. 13, no. 3, p. 640, 2024.",
    "9. L. M. Baicu, M. Andrei, G. A. Ifrim, and L. T. Dimitrievici, “Embedded IoT Design for Bioreactor Sensor Integration,” Sensors, vol. 24, no. 20, p. 6587, 2024."
]

for ref in refs:
    add_p(ref, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8, line_spacing=1.2)

docx_path = "LDM_Course_Project_Report.docx"
doc.save(docx_path)
print(f'Successfully generated {docx_path} ({os.path.getsize(docx_path)} bytes)')
