class PredictiveEngine {
  constructor() {
    this.model = null;
    this.isTrained = false;
    this.bounds = {
      temp: { min: 15, max: 45 },
      hum: { min: 20, max: 100 },
      time: { min: 0, max: 1440 },
      power: { min: 0, max: 100 },
      cost: { min: 0, max: 1000 }
    };
  }

  _parseTimeToMinutes(timeStr) {
    if (!timeStr) return 720;
    const match = timeStr.match(/(\d+):(\d+)/);
    if (!match) return 720;
    let hours = parseInt(match[1], 10);
    const mins = parseInt(match[2], 10);
    if (timeStr.includes("PM") && hours < 12) hours += 12;
    if (timeStr.includes("AM") && hours === 12) hours = 0;
    return hours * 60 + mins;
  }

  _normalize(val, min, max) { return (Math.max(min, Math.min(max, val)) - min) / (max - min); }
  _denormalize(val, min, max) { return val * (max - min) + min; }

  // Restores memory after a page refresh!
  async loadModel() {
    if (typeof tf === "undefined") {
      console.warn("[ML] TensorFlow.js is not loaded.");
      return false;
    }
    try {
      this.model = await tf.loadLayersModel('localstorage://aeronode-power-model');
      this.isTrained = true;
      console.log("[ML] Saved Power/Cost model loaded successfully.");
      return true;
    } catch (e) {
      this.buildModel();
      return false;
    }
  }

  buildModel() {
    if (typeof tf === "undefined") return;
    try {
      this.model = tf.sequential();
      this.model.add(tf.layers.dense({ units: 16, activation: 'relu', inputShape: [3] }));
      this.model.add(tf.layers.dense({ units: 8, activation: 'relu' }));
      this.model.add(tf.layers.dense({ units: 2 })); // Predicts Power & Cost
      this.model.compile({ optimizer: tf.train.adam(0.01), loss: 'meanSquaredError' });
    } catch (err) {
      console.warn("[ML] Failed to initialize TensorFlow model:", err);
    }
  }

  async trainModel() {
    try {
      // 1. Fetch baseline dataset (800 records) to guarantee convergence and high baseline accuracy
      let baseline = [];
      try {
        const res = await fetch('./trained_data.json');
        if (res.ok) {
          baseline = await res.json();
        }
      } catch (e) {
        console.warn("[ML] Failed to fetch baseline dataset. Using local storage only.", e);
      }

      // 2. Fetch user-recorded telemetry archive from local storage
      const raw = localStorage.getItem('fanTelemetryArchive');
      let userArchive = raw ? JSON.parse(raw) : [];

      // 3. Merge baseline and user-recorded telemetry
      let archive = [...baseline, ...userArchive];
      archive = archive.filter(entry => entry.power && entry.power > 0);

      // Now we have the full combined dataset (800+ records)
      if (archive.length < 10) {
        console.info(`[ML] Waiting for data (${archive.length}/10).`);
        return false;
      }

      if (!this.model) await this.loadModel();

      const inputs = []; const outputs = [];
      let maxPower = 50; let maxCost = 500;
      archive.forEach(e => { maxPower = Math.max(maxPower, e.power); maxCost = Math.max(maxCost, e.cost); });
      this.bounds.power.max = maxPower * 1.2; 
      this.bounds.cost.max = maxCost * 1.2;

      archive.forEach(entry => {
        inputs.push([
          this._normalize(entry.temp, this.bounds.temp.min, this.bounds.temp.max),
          this._normalize(entry.hum, this.bounds.hum.min, this.bounds.hum.max),
          this._normalize(this._parseTimeToMinutes(entry.time), this.bounds.time.min, this.bounds.time.max)
        ]);
        outputs.push([
          this._normalize(entry.power, this.bounds.power.min, this.bounds.power.max),
          this._normalize(entry.cost, this.bounds.cost.min, this.bounds.cost.max)
        ]);
      });

      const xs = tf.tensor2d(inputs, [inputs.length, 3]);
      const ys = tf.tensor2d(outputs, [outputs.length, 2]);

      await this.model.fit(xs, ys, {
        epochs: 18,
        batchSize: 32,
        shuffle: true,
        yieldEvery: 'epoch'
      });
      xs.dispose(); ys.dispose();

      this.isTrained = true;
      await this.model.save('localstorage://aeronode-power-model'); // Save to browser
      return true;
    } catch (e) {
      return false;
    }
  }

  async predictCost(temp, hum) {
    if (!this.isTrained || !this.model) return null;
    try {
      const now = new Date();
      const timeMins = now.getHours() * 60 + now.getMinutes();
      const tensor = tf.tensor2d([[
        this._normalize(temp, this.bounds.temp.min, this.bounds.temp.max),
        this._normalize(hum, this.bounds.hum.min, this.bounds.hum.max),
        this._normalize(timeMins, this.bounds.time.min, this.bounds.time.max)
      ]]);
      
      const prediction = this.model.predict(tensor);
      const data = await prediction.data();
      tensor.dispose(); prediction.dispose();

      return {
        wattage: Math.max(0, this._denormalize(data[0], this.bounds.power.min, this.bounds.power.max)),
        cost: Math.max(0, this._denormalize(data[1], this.bounds.cost.min, this.bounds.cost.max))
      };
    } catch (e) { return null; }
  }
}

window.mlEngine = new PredictiveEngine();
try {
  window.mlEngine.loadModel();
} catch (e) {
  console.warn("[ML] Failed to trigger loadModel on startup:", e);
}