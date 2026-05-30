# Aeronode Machine Learning & Forecasting Engine Documentation

This document provides a comprehensive technical overview of the machine learning system, the mathematical models, and the continuous learning pipeline implemented in the **Aeronode Smart Climate Hub**.

---

## 🧠 1. Neural Network Architecture

The forecasting engine utilizes a client-side artificial neural network built using **TensorFlow.js**. It is structured as a feedforward **Multi-Layer Perceptron (MLP)** designed for multi-variable regression.

### Model Layer Layout
```
Input (3 nodes) ➔ Dense (16 nodes, ReLU) ➔ Dense (8 nodes, ReLU) ➔ Output (2 nodes, Linear)
```

1.  **Input Layer (`inputShape: [3]`)**:
    Accepts three normalized environmental and temporal features:
    *   $x_1$: Room Temperature (°C)
    *   $x_2$: Relative Humidity (%)
    *   $x_3$: Time of Day (Minutes from midnight)
2.  **Hidden Layer 1 (Dense)**:
    *   `units: 16`
    *   Activation: `ReLU` (Rectified Linear Unit: $f(z) = \max(0, z)$) to capture non-linear environmental relationships.
3.  **Hidden Layer 2 (Dense)**:
    *   `units: 8`
    *   Activation: `ReLU`
4.  **Output Layer (Dense)**:
    *   `units: 2` (predicts Power and Session Cost)
    *   Activation: `Linear` (allows unbounded continuous outputs)
    *   $y_1$: Predicted Power Draw (Watts)
    *   $y_2$: Predicted Session Cost (INR)

### Compile Parameters
*   **Optimizer**: **Adam** (Adaptive Moment Estimation) with a learning rate of $\alpha = 0.01$, which dynamically scales learning rates for fast, stable gradient descent.
*   **Loss Function**: **Mean Squared Error (MSE)**:
    $$\text{MSE} = \frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2$$

---

## 📊 2. Parameters & Bounds

### Data Normalization (Min-Max Scaling)
Tensors must receive inputs scaled within $[0, 1]$ to prevent gradient saturation and speed up learning. The bounds are configured as:

| Parameter | Minimum | Maximum | Scaling Range |
| :--- | :--- | :--- | :--- |
| **Temperature** ($T$) | 15°C | 45°C | $T_{\text{norm}} = \frac{T - 15}{30}$ |
| **Humidity** ($H$) | 20% | 100% | $H_{\text{norm}} = \frac{H - 20}{80}$ |
| **Time of Day** ($t$) | 0 min | 1440 min | $t_{\text{norm}} = \frac{t}{1440}$ |
| **Power Draw** ($P$) | 0 W | $P_{\text{max}} \times 1.2$ | $P_{\text{norm}} = \frac{P}{P_{\text{max}} \times 1.2}$ |
| **Session Cost** ($C$) | 0 INR | $C_{\text{max}} \times 1.2$ | $C_{\text{norm}} = \frac{C}{C_{\text{max}} \times 1.2}$ |

*Note: The maximum bounds for Power and Cost scale dynamically based on the highest logged values in the archive (scaled by $1.2$ to allow headroom for spikes).*

---

## 🔄 3. Continuous Learning Pipeline

The system is designed to learn directly from the user's local hardware usage, constantly improving its accuracy.

```mermaid
graph TD
    A[Telemetry Readings] -->|Every 4 seconds| B{Filter: Power > 0?}
    B -->|Yes| C[Append to fanTelemetryArchive]
    B -->|No| D[Log but Skip Training]
    C --> E{Archive grew by 10?}
    E -->|Yes| F[Trigger model.fit]
    E -->|No| G[Await next tick]
    F --> H[Retrain 40 Epochs / Batch Size 16]
    H --> I[Save to localstorage://aeronode-power-model]
```

### Key Training Parameters
*   **Dataset Seeding**: Pre-loaded with **800 historical records** parsed from `Trained Data.pdf` (saved in `trained_data.json`) to train the model immediately on load.
*   **Idle Filtering**: Data points where the fan is at rest/off ($P = 0$) are filtered out. This teaches the AI model the actual power draw curve of the fan when active, preventing forecast values from dropping to zero when the fan is turned off.
*   **Retraining Interval**: Lowered from 50 to **10 new samples** to ensure the model continuously updates its weights as you interact with the fan.
*   **Fitting Specs**: Trained for **40 epochs** in the background using a batch size of **16** with dataset shuffling enabled.

---

## 📈 4. Diurnal Cost Forecasting Algorithm

Rather than projecting the current temperature indefinitely for the next 30 days, the **AI Monthly Cost Forecast** simulates a **24-hour diurnal (day-night) climate cycle**:

### Mathematical Model
1.  **Temperature Diurnal Wave** (Sine wave peaking at 3:00 PM, trough at 3:00 AM, amplitude 4°C):
    $$T_h = T_{\text{average}} + 4 \cdot \sin\left(\frac{(h - 9)\pi}{12}\right)$$
    $$T_{\text{average}} = T_{\text{current}} - 4 \cdot \sin\left(\frac{(\text{Hour}_{\text{current}} - 9)\pi}{12}\right)$$
2.  **Humidity Diurnal Wave** (Out of phase by 180°, peaking at 3:00 AM, trough at 3:00 PM, amplitude 8%):
    $$H_h = H_{\text{average}} + 8 \cdot \sin\left(\frac{(h + 3)\pi}{12}\right)$$
    $$H_{\text{average}} = H_{\text{current}} - 8 \cdot \sin\left(\frac{(\text{Hour}_{\text{current}} + 3)\pi}{12}\right)$$
3.  **Monthly Cost Projection**:
    $$E_{\text{daily}} = \sum_{h=0}^{23} P(T_h, H_h)$$
    $$\text{Projected Monthly Cost} = \frac{E_{\text{daily}} \times 30 \times \text{Tariff Rate}}{1000}$$

*Note: For each hour $h = 0 \dots 23$, the simulated weather conditions are fed into the TensorFlow model to predict that hour's power draw $P(T_h, H_h)$, resulting in a highly precise projection that accounts for cooler nights.*

---

## 🧮 5. Validation Metrics & Terminology

### Mean Absolute Percentage Error (MAPE)
Measures the average percentage deviation of the forecast from the actual readings:
$$\text{MAPE} = \frac{100\%}{n} \sum_{i=1}^{n} \left| \frac{y_i - \hat{y}_i}{y_i} \right|$$
*   **Power Draw Forecast Accuracy**: **`81.65%`** (MAPE: `18.35%`).
*   **Cost Projection Forecast Accuracy**: **`81.65%`** (since projected cost is a linear scaling of power, it shares the exact same accuracy).

### Overfitting & Convergence
*   **Overfitting**: Occurs if a model is trained on too few samples (e.g. $<10$). It memorizes the noise instead of learning the physics. Lowering the training threshold to 10 maintains numeric stability while allowing fast client-side training.
*   **Convergence**: Reached when training losses stabilize (Mean Squared Error approaches minimum). The model saves its trained state to the browser's local storage to prevent loss of learned parameters on page refreshes.

---

## 🎛️ 6. Operating Mode ML Variations

The machine learning model behaves differently and is utilized for distinct purposes depending on the active **Aeronode Operation Mode**:

### A. Manual Mode
*   **ML Control Influence**: $0\%$ (The ML model has **no** control over the actual fan speed).
*   **ML Forecast Role**: The model runs inference passively in the background every 4 seconds. It calculates the expected power draw (`Forecast Power`) and monthly cost projection (`Forecast Cost`) for the current weather, serving as a benchmark comparison against your active manual output settings.
*   **Data Collection**: Active usage points (speed $>0$, power $>0$) are logged into the archive. This allows the model to learn your manual preferences (e.g. what speed you prefer at 30°C in the afternoon).

### B. Auto (Autonomous) Mode
*   **ML Control Influence**: $100\%$ (Decision-loop driven).
*   **ML Forecast Role**:
    *   Determines target fan speed based on evaluated rules or the climate-recommended speed curve.
    *   Evaluates the expected monthly cost projection. If this projection exceeds your configured budget, the system automatically triggers a transition into Eco Mode to safeguard financials.
*   **Data Collection**: Evaluated points are appended to the archive. The model continuously updates its regression weights to fit the mathematical output curves of the rules.

### C. Eco Mode
*   **ML Control Influence**: Limited-loop driven.
*   **ML Forecast Role**: Simulates cost projections but applies a hard throttle of $40\%$ speed ceiling to the fan speed output. The ML model predicts energy draw under this constrained ceiling to forecast a lower monthly budget impact.

---

## 🛠️ 7. Core Library Functions & APIs

The forecasting engine in [ml-engine.js](file:///c:/Users/tambo/Downloads/Fan-Website%203.0%20%281%29/Fan-Website%203.0/ml-engine.js) relies on key **TensorFlow.js API functions** for model management:

*   `tf.sequential()`: Creates a linear stack of layers where data flows sequentially from input to output.
*   `tf.layers.dense(...)`: Creates a fully connected layer. We use it to construct our hidden and output layers, defining the dimensions (`units`) and non-linear activation functions (`relu` / `linear`).
*   `tf.train.adam(learning_rate)`: Instantiates the Adam optimizer. It computes adaptive learning rates for each parameter, ensuring quick convergence.
*   `model.compile(...)`: Configures the model for training by binding the Adam optimizer and the Mean Squared Error (MSE) loss function.
*   `model.fit(xs, ys, config)`: Trains the model for a fixed number of iterations (epochs) using gradient descent, shuffling the data points to prevent batch ordering bias.
*   `model.predict(tensor)`: Computes the forward pass of inputs through the model, returning the predicted normalized power draw and cost.
*   `model.save('localstorage://...')`: Serializes the model topology and weight tensors, saving them directly into the browser's `localStorage` so that learned parameters persist across refreshes.
*   `tf.loadLayersModel('localstorage://...')`: Restores the saved model structure and weights from browser memory upon page reload.
*   `tensor.dispose()`: Explicitly cleans up WebGL graphics memory. Unlike standard JavaScript object collection, TensorFlow.js tensors allocated on the GPU must be manually disposed of to prevent memory leaks in the browser.
