// audio-engine.js

/**
 * AERONODE Procedural Audio Engine
 * Uses the Web Audio API to synthetically generate UI feedback and kinetic fan soundscapes
 * completely entirely on the fly via mathematical oscillators. No audio files required.
 */
const AudioEngine = {
  ctx: null,
  masterGain: null,
  fanNoise: null,
  fanFilter: null,
  fanGain: null,
  initialized: false,
  fanMuted: false,
  
  toggleFanMute() {
    this.fanMuted = !this.fanMuted;
    console.log(`[Audio] Fan sound ${this.fanMuted ? 'muted' : 'unmuted'}`);
    return this.fanMuted;
  },
  
  init() {
    if (this.initialized) return;
    
    // Initialize Audio Context (must be triggered by user interaction)
    this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    
    this.masterGain = this.ctx.createGain();
    this.masterGain.gain.value = 0.4; // Softer master volume limit
    this.masterGain.connect(this.ctx.destination);
    
    // --- 1. PREMIUM AIRFLOW SYNTHESIZER (WHITE NOISE) ---
    // Generate 2 seconds of seamless white noise
    const bufferSize = this.ctx.sampleRate * 2;
    const noiseBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const output = noiseBuffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
        output[i] = Math.random() * 2 - 1;
    }
    
    this.fanNoise = this.ctx.createBufferSource();
    this.fanNoise.buffer = noiseBuffer;
    this.fanNoise.loop = true;
    
    // Apply a Lowpass filter to shape the static into "rushing wind"
    this.fanFilter = this.ctx.createBiquadFilter();
    this.fanFilter.type = 'lowpass';
    this.fanFilter.frequency.value = 150; // Deep rumble idle
    this.fanFilter.Q.value = 0.5; // Smooth, low resonance
    
    this.fanGain = this.ctx.createGain();
    this.fanGain.gain.value = 0; // Starts silent
    
    // Connect standard routing hierarchy
    this.fanNoise.connect(this.fanFilter);
    this.fanFilter.connect(this.fanGain);
    this.fanGain.connect(this.masterGain);
    this.fanNoise.start();
    
    this.initialized = true;
    console.log("AERONODE Audio Engine: Active (Airflow Mode)");
    
    // --- 2. GLOBAL UI CLICK & TOUCH OVERLAY (Mobile & Desktop) ---
    const unlockAudio = () => {
      if (this.ctx && this.ctx.state === 'suspended') {
        this.ctx.resume().catch(() => {});
      }
    };
    window.addEventListener('touchstart', unlockAudio, { passive: true, once: true });
    window.addEventListener('pointerdown', unlockAudio, { passive: true, once: true });

    document.body.addEventListener('click', (e) => {
      // Autoresume if browser paused audio
      if (this.ctx.state === 'suspended') this.ctx.resume();
      
      const target = e.target.closest('button, .mode-btn, .nav-link, .tile-value');
      if (target) {
          const isPrimary = target.classList.contains('primary');
          const isDanger = target.classList.contains('power-btn');
          this.playClick(isPrimary ? 'primary' : isDanger ? 'danger' : 'standard');
      }
    });
    
    // Boot the perpetual listener loop
    this.updateFanLoop();
  },
  
  playClick(type = 'standard') {
    if (this.fanMuted) return;
    if (!this.ctx || this.ctx.state === 'suspended') return;
    
    const clickOsc = this.ctx.createOscillator();
    const clickGain = this.ctx.createGain();
    
    clickOsc.type = 'sine';
    
    // Tone differentiation
    let startFreq = 800;
    let endFreq = 400;
    if (type === 'primary') {
        startFreq = 1200;
        endFreq = 800;
        clickOsc.type = 'triangle';
    } else if (type === 'danger') {
        startFreq = 300;
        endFreq = 150;
        clickOsc.type = 'square';
    }
    
    clickOsc.frequency.setValueAtTime(startFreq, this.ctx.currentTime);
    clickOsc.frequency.exponentialRampToValueAtTime(endFreq, this.ctx.currentTime + 0.05);
    
    // Softer UI clicks (0.12 max volume)
    clickGain.gain.setValueAtTime(0.12, this.ctx.currentTime);
    clickGain.gain.exponentialRampToValueAtTime(0.01, this.ctx.currentTime + 0.05);
    
    clickOsc.connect(clickGain);
    clickGain.connect(this.masterGain);
    clickOsc.start();
    clickOsc.stop(this.ctx.currentTime + 0.05);
  },
  
  _lastSpeed: -1,
  _lastMuted: false,

  updateFanLoop() {
    requestAnimationFrame(() => this.updateFanLoop());
    if (!this.initialized || document.hidden) return;
    
    // Pull active dynamic float tied to Three.js render loop (0.0 to 0.5)
    const currentSpeed = window.aeronodeFanSpeed || 0;
    const normalizedSpeed = Math.min(Math.max(currentSpeed / 0.5, 0), 1);
    
    // Only update AudioContext nodes if speed or mute state actually changed (saves CPU cycles)
    if (Math.abs(normalizedSpeed - this._lastSpeed) < 0.005 && this.fanMuted === this._lastMuted) {
      return;
    }
    this._lastSpeed = normalizedSpeed;
    this._lastMuted = this.fanMuted;
    
    // Audio physics mapping (Airflow simulation)
    const targetCutoff = 150 + (normalizedSpeed * 1650); 
    const targetVol = this.fanMuted ? 0 : (normalizedSpeed * 0.85);
    
    if (this.fanFilter && this.fanGain && this.ctx) {
      this.fanFilter.frequency.setTargetAtTime(targetCutoff, this.ctx.currentTime, 0.15);
      this.fanGain.gain.setTargetAtTime(targetVol, this.ctx.currentTime, 0.15);
    }
  }
};

// Auto-suspend Web Audio when tab is hidden/backgrounded to save battery on mobile
document.addEventListener("visibilitychange", () => {
  if (!AudioEngine.ctx) return;
  if (document.hidden && AudioEngine.ctx.state === "running") {
    AudioEngine.ctx.suspend().catch(() => {});
  } else if (!document.hidden && AudioEngine.ctx.state === "suspended") {
    AudioEngine.ctx.resume().catch(() => {});
  }
}, { passive: true });

// Browsers restrict audio playing before a user interaction.
// Silently mount it natively on the very first touch or click anywhere on the page.
const triggerInit = () => { AudioEngine.init(); };
['click', 'touchstart', 'pointerdown'].forEach(evt => {
    document.addEventListener(evt, triggerInit, { once: true, passive: true });
});
