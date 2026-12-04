/*
 * 本書の WebGL デモの共通の実行部.
 *
 * glsl-demo ディレクティブが出力した <div class="glsl-demo"> を探し、
 * 中に書き込まれたフラグメントシェーダーを WebGL 2 で実行する。
 * 頂点シェーダーは画面全体を覆う四角形を描くだけで、色はすべて
 * フラグメントシェーダーが画素ごとに決める。
 *
 * - 画面に見えているデモだけを描画する（Chrome は同時に使える WebGL の
 *   コンテキストの数に上限があり、描画の負荷も下げたいため）。
 * - WebGL 2 が使えない場合や、シェーダーのコンパイルに失敗した場合は、
 *   代わりの画像かメッセージを表示する。
 */
(function () {
  "use strict";

  var VERTEX_SHADER = [
    "#version 300 es",
    "in vec2 a_position;",
    "void main() {",
    "  gl_Position = vec4(a_position, 0.0, 1.0);",
    "}"
  ].join("\n");

  function formatValue(value, step) {
    var digits = 0;
    if (step < 1) {
      digits = Math.min(4, Math.ceil(-Math.log10(step)));
    }
    return Number(value).toFixed(digits);
  }

  function showFallback(root, message) {
    var view = root.querySelector(".glsl-demo-view");
    view.innerHTML = "";
    var fallback = root.getAttribute("data-fallback");
    if (fallback) {
      var img = document.createElement("img");
      img.src = fallback;
      img.alt = "デモの静止画";
      img.className = "glsl-demo-fallback-image";
      view.appendChild(img);
    }
    var p = document.createElement("p");
    p.className = "glsl-demo-message";
    p.textContent = message;
    view.appendChild(p);
    var controls = root.querySelector(".glsl-demo-controls");
    controls.style.display = "none";
  }

  function compile(gl, type, source) {
    var shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      var log = gl.getShaderInfoLog(shader);
      gl.deleteShader(shader);
      throw new Error(log);
    }
    return shader;
  }

  function Demo(root) {
    this.root = root;
    this.config = JSON.parse(root.getAttribute("data-config"));
    this.source = root.querySelector("script[type='x-shader/x-fragment']").textContent.trim();
    this.values = {};
    this.view = [0.0, 0.0, 1.0];
    this.mouse = [0.0, 0.0];
    this.time = 0.0;
    this.playing = this.config.animate;
    this.visible = false;
    this.started = false;
    this.needsDraw = true;
    this.lastTimestamp = null;
    this.buildControls();
  }

  Demo.prototype.buildControls = function () {
    var self = this;
    var box = this.root.querySelector(".glsl-demo-controls");
    this.config.controls.forEach(function (c) {
      var label = document.createElement("label");
      label.className = "glsl-demo-control";
      var name = document.createElement("span");
      name.className = "glsl-demo-label";
      name.textContent = c.label;
      label.appendChild(name);
      self.values[c.name] = c.value;
      var input;
      if (c.type === "slider") {
        input = document.createElement("input");
        input.type = "range";
        input.min = c.min;
        input.max = c.max;
        input.step = c.step;
        input.value = c.value;
        var output = document.createElement("span");
        output.className = "glsl-demo-value";
        output.textContent = formatValue(c.value, c.step);
        input.addEventListener("input", function () {
          self.values[c.name] = parseFloat(input.value);
          output.textContent = formatValue(input.value, c.step);
          self.requestDraw();
        });
        label.appendChild(input);
        label.appendChild(output);
      } else if (c.type === "checkbox") {
        input = document.createElement("input");
        input.type = "checkbox";
        input.checked = c.value > 0.5;
        input.addEventListener("change", function () {
          self.values[c.name] = input.checked ? 1.0 : 0.0;
          self.requestDraw();
        });
        label.insertBefore(input, name);
      } else if (c.type === "select") {
        input = document.createElement("select");
        c.options.forEach(function (text, i) {
          var option = document.createElement("option");
          option.value = i;
          option.textContent = text;
          input.appendChild(option);
        });
        input.value = c.value;
        input.addEventListener("change", function () {
          self.values[c.name] = parseFloat(input.value);
          self.requestDraw();
        });
        label.appendChild(input);
      }
      box.appendChild(label);
    });

    if (this.config.animate) {
      var play = document.createElement("button");
      play.type = "button";
      play.className = "glsl-demo-button";
      play.textContent = "一時停止";
      play.addEventListener("click", function () {
        self.playing = !self.playing;
        play.textContent = self.playing ? "一時停止" : "再生";
        self.lastTimestamp = null;
        self.requestDraw();
      });
      box.appendChild(play);
    }
    if (this.config.pan) {
      var reset = document.createElement("button");
      reset.type = "button";
      reset.className = "glsl-demo-button";
      reset.textContent = "表示を戻す";
      reset.addEventListener("click", function () {
        self.view = [0.0, 0.0, 1.0];
        self.requestDraw();
      });
      box.appendChild(reset);
    }
  };

  Demo.prototype.start = function () {
    var view = this.root.querySelector(".glsl-demo-view");
    var canvas = document.createElement("canvas");
    canvas.className = "glsl-demo-canvas";
    canvas.style.height = this.config.height + "px";
    view.appendChild(canvas);
    var gl = canvas.getContext("webgl2", { antialias: false, preserveDrawingBuffer: false });
    if (!gl) {
      canvas.remove();
      showFallback(this.root, "このブラウザーでは WebGL 2 が使えないため、静止画を表示している。");
      return;
    }
    try {
      var program = gl.createProgram();
      gl.attachShader(program, compile(gl, gl.VERTEX_SHADER, VERTEX_SHADER));
      gl.attachShader(program, compile(gl, gl.FRAGMENT_SHADER, this.source));
      gl.linkProgram(program);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        throw new Error(gl.getProgramInfoLog(program));
      }
    } catch (error) {
      console.error("glsl-demo: シェーダーのコンパイルに失敗した\n" + error.message);
      canvas.remove();
      showFallback(this.root, "シェーダーのコンパイルに失敗したため、静止画を表示している。");
      return;
    }
    gl.useProgram(program);
    var buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    var position = gl.getAttribLocation(program, "a_position");
    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);

    this.canvas = canvas;
    this.gl = gl;
    this.uniforms = {
      resolution: gl.getUniformLocation(program, "u_resolution"),
      time: gl.getUniformLocation(program, "u_time"),
      view: gl.getUniformLocation(program, "u_view"),
      mouse: gl.getUniformLocation(program, "u_mouse")
    };
    var self = this;
    this.controlUniforms = {};
    this.config.controls.forEach(function (c) {
      self.controlUniforms[c.name] = gl.getUniformLocation(program, "u_" + c.name);
    });
    this.mouse = [canvas.clientWidth * 0.5, canvas.clientHeight * 0.5];
    this.attachPointer();
    this.started = true;
    this.requestDraw();
  };

  Demo.prototype.pixelRatio = function () {
    return Math.min(window.devicePixelRatio || 1, 2);
  };

  Demo.prototype.attachPointer = function () {
    var self = this;
    var canvas = this.canvas;
    var dragging = false;
    var last = null;

    function local(event) {
      var rect = canvas.getBoundingClientRect();
      return [event.clientX - rect.left, rect.bottom - event.clientY];
    }

    canvas.addEventListener("pointerdown", function (event) {
      dragging = true;
      last = local(event);
      self.mouse = last;
      canvas.setPointerCapture(event.pointerId);
      self.requestDraw();
    });
    canvas.addEventListener("pointermove", function (event) {
      if (!dragging) {
        return;
      }
      var p = local(event);
      if (self.config.pan) {
        var scale = 1.0 / (canvas.clientHeight * self.view[2]);
        self.view[0] -= (p[0] - last[0]) * scale;
        self.view[1] -= (p[1] - last[1]) * scale;
      }
      self.mouse = p;
      last = p;
      self.requestDraw();
    });
    function stop() {
      dragging = false;
    }
    canvas.addEventListener("pointerup", stop);
    canvas.addEventListener("pointercancel", stop);
    if (this.config.pan) {
      canvas.addEventListener("wheel", function (event) {
        event.preventDefault();
        var p = local(event);
        var h = canvas.clientHeight;
        var cx = (p[0] - 0.5 * canvas.clientWidth) / h;
        var cy = (p[1] - 0.5 * h) / h;
        var zoom = self.view[2];
        var newZoom = Math.min(Math.max(zoom * Math.exp(-event.deltaY * 0.001), 0.05), 200.0);
        // カーソルの下にある点が動かないように中心を移動する
        self.view[0] += cx / zoom - cx / newZoom;
        self.view[1] += cy / zoom - cy / newZoom;
        self.view[2] = newZoom;
        self.requestDraw();
      }, { passive: false });
    }
  };

  Demo.prototype.requestDraw = function () {
    this.needsDraw = true;
  };

  Demo.prototype.frame = function (timestamp) {
    if (!this.started || !this.visible) {
      this.lastTimestamp = null;
      return;
    }
    if (this.playing) {
      if (this.lastTimestamp !== null) {
        this.time += Math.min((timestamp - this.lastTimestamp) / 1000.0, 0.1);
      }
      this.lastTimestamp = timestamp;
      this.needsDraw = true;
    }
    var ratio = this.pixelRatio();
    var width = Math.round(this.canvas.clientWidth * ratio);
    var height = Math.round(this.canvas.clientHeight * ratio);
    if (this.canvas.width !== width || this.canvas.height !== height) {
      this.canvas.width = width;
      this.canvas.height = height;
      this.needsDraw = true;
    }
    if (!this.needsDraw) {
      return;
    }
    this.needsDraw = false;
    var gl = this.gl;
    var u = this.uniforms;
    gl.viewport(0, 0, width, height);
    gl.uniform2f(u.resolution, width, height);
    gl.uniform1f(u.time, this.time);
    gl.uniform3f(u.view, this.view[0], this.view[1], this.view[2]);
    gl.uniform2f(u.mouse, this.mouse[0] * ratio, this.mouse[1] * ratio);
    for (var name in this.controlUniforms) {
      if (this.controlUniforms[name] !== null) {
        gl.uniform1f(this.controlUniforms[name], this.values[name]);
      }
    }
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  };

  function init() {
    var demos = [];
    document.querySelectorAll(".glsl-demo").forEach(function (root) {
      demos.push(new Demo(root));
    });
    if (demos.length === 0) {
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var demo = demos.find(function (d) { return d.root === entry.target; });
        demo.visible = entry.isIntersecting;
        if (demo.visible && !demo.started) {
          demo.start();
        }
        demo.requestDraw();
      });
    }, { rootMargin: "100px" });
    demos.forEach(function (d) { observer.observe(d.root); });

    function loop(timestamp) {
      demos.forEach(function (d) { d.frame(timestamp); });
      window.requestAnimationFrame(loop);
    }
    window.requestAnimationFrame(loop);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
