/* MetallicPaint (React Bits, reactbits.dev), ported to plain JS: liquid-metal fill of a logo in WebGL2.
   Use: <div class="metal" data-src="logo.png" [data-light] [data-instant] [data-color="#fff"] [data-scale=".6"]><img ...fallback></div>
   data-instant: no fade-in, the metal shows fully as soon as it is ready.
   Used on the landing intro's OLLY wordmark. Starts when the element is shown (the intro hides it when skipped);
   without WebGL2 the fallback image stays. Decorative only. */
(function () {
  'use strict';
  var WORKING_SIZE = 512, MAX_SIDE = 2048, MAX_PIXELS = 2560 * 1600 * 2, STRIP_PIXELS = 1 << 18, RELAX_BUDGET = 1 << 21;

  var VERTEX = `#version 300 es
layout(location = 0) in vec2 a_position;
uniform vec2 u_resolution;
uniform float u_imageAspect;
uniform float u_scale;
uniform float u_rotation;
out vec2 v_imageUV;
void main() {
  gl_Position = vec4(a_position, 0.0, 1.0);
  vec2 uv = a_position * 0.5;
  float r = u_rotation * 3.14159265358979323846 / 180.0;
  mat2 turn = mat2(cos(r), sin(r), -sin(r), cos(r));
  vec2 imageBox;
  imageBox.x = min(u_resolution.x / u_imageAspect, u_resolution.y) * u_imageAspect;
  imageBox.y = imageBox.x / u_imageAspect;
  v_imageUV = uv * (u_resolution / imageBox) / u_scale;
  v_imageUV.x *= u_imageAspect;
  v_imageUV = turn * v_imageUV;
  v_imageUV.x /= u_imageAspect;
  v_imageUV += 0.5;
  v_imageUV.y = 1.0 - v_imageUV.y;
}`;

  var FRAGMENT = `#version 300 es
precision highp float;
uniform sampler2D u_image;
uniform vec2 u_resolution;
uniform float u_time;
uniform vec4 u_colorBack;
uniform vec4 u_colorTint;
uniform float u_softness;
uniform float u_repetition;
uniform float u_shiftRed;
uniform float u_shiftBlue;
uniform float u_distortion;
uniform float u_contour;
uniform float u_angle;
uniform vec2 u_tilt;
uniform float u_reveal;
uniform float u_light;
in vec2 v_imageUV;
out vec4 fragColor;
#define PI 3.14159265358979323846
vec2 rotate(vec2 uv, float th) { return mat2(cos(th), sin(th), -sin(th), cos(th)) * uv; }
vec3 permute(vec3 x) { return mod(((x * 34.0) + 1.0) * x, 289.0); }
float snoise(vec2 v) {
  const vec4 C = vec4(0.211324865405187, 0.366025403784439, -0.577350269189626, 0.024390243902439);
  vec2 i = floor(v + dot(v, C.yy));
  vec2 x0 = v - i + dot(i, C.xx);
  vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
  vec4 x12 = x0.xyxy + C.xxzz;
  x12.xy -= i1;
  i = mod(i, 289.0);
  vec3 p = permute(permute(i.y + vec3(0.0, i1.y, 1.0)) + i.x + vec3(0.0, i1.x, 1.0));
  vec3 m = max(0.5 - vec3(dot(x0, x0), dot(x12.xy, x12.xy), dot(x12.zw, x12.zw)), 0.0);
  m = m * m;
  m = m * m;
  vec3 x = 2.0 * fract(p * C.www) - 1.0;
  vec3 h = abs(x) - 0.5;
  vec3 ox = floor(x + 0.5);
  vec3 a0 = x - ox;
  m *= 1.79284291400159 - 0.85373472095314 * (a0 * a0 + h * h);
  vec3 g;
  g.x = a0.x * x0.x + h.x * x0.y;
  g.yz = a0.yz * x12.xz + h.yz * x12.yw;
  return 130.0 * dot(m, g);
}
float getColorChanges(float c1, float c2, float stripe, vec3 w, float blur, float bump, float tint) {
  float ch = mix(c2, c1, smoothstep(0.0, 2.0 * blur, stripe));
  float border = w[0];
  ch = mix(ch, c2, smoothstep(border, border + 2.0 * blur, stripe));
  bump = smoothstep(0.2, 0.8, bump);
  border = w[0] + 0.4 * (1.0 - bump) * w[1];
  ch = mix(ch, c1, smoothstep(border, border + 2.0 * blur, stripe));
  border = w[0] + 0.5 * (1.0 - bump) * w[1];
  ch = mix(ch, c2, smoothstep(border, border + 2.0 * blur, stripe));
  border = w[0] + w[1];
  ch = mix(ch, c1, smoothstep(border, border + 2.0 * blur, stripe));
  float gradientT = (stripe - w[0] - w[1]) / w[2];
  float gradient = mix(c1, c2, smoothstep(0.0, 1.0, gradientT));
  ch = mix(ch, gradient, smoothstep(border, border + 0.5 * blur, stripe));
  ch = mix(ch, 1.0 - min(1.0, (1.0 - ch) / max(tint, 0.0001)), u_colorTint.a);
  return ch;
}
float getImgFrame(vec2 uv, float th) {
  float frame = 1.0;
  frame *= smoothstep(0.0, th, uv.y);
  frame *= 1.0 - smoothstep(1.0 - th, 1.0, uv.y);
  frame *= smoothstep(0.0, th, uv.x);
  frame *= 1.0 - smoothstep(1.0 - th, 1.0, uv.x);
  return frame;
}
float blurEdge3x3(sampler2D tex, vec2 uv, vec2 dudx, vec2 dudy, float radius, float centerSample) {
  vec2 texel = 1.0 / vec2(textureSize(tex, 0));
  vec2 r = radius * texel;
  float sum = 4.0 * centerSample;
  sum += 2.0 * textureGrad(tex, uv + vec2(0.0, -r.y), dudx, dudy).r;
  sum += 2.0 * textureGrad(tex, uv + vec2(0.0, r.y), dudx, dudy).r;
  sum += 2.0 * textureGrad(tex, uv + vec2(-r.x, 0.0), dudx, dudy).r;
  sum += 2.0 * textureGrad(tex, uv + vec2(r.x, 0.0), dudx, dudy).r;
  sum += textureGrad(tex, uv + vec2(-r.x, -r.y), dudx, dudy).r;
  sum += textureGrad(tex, uv + vec2(r.x, -r.y), dudx, dudy).r;
  sum += textureGrad(tex, uv + vec2(-r.x, r.y), dudx, dudy).r;
  sum += textureGrad(tex, uv + vec2(r.x, r.y), dudx, dudy).r;
  return sum / 16.0;
}
void main() {
  const float firstFrameOffset = 2.8;
  float t = 0.3 * (u_time + firstFrameOffset);
  vec2 uv = v_imageUV;
  vec2 dudx = dFdx(v_imageUV);
  vec2 dudy = dFdy(v_imageUV);
  vec4 img = textureGrad(u_image, uv, dudx, dudy);
  float cycleWidth = u_repetition;
  vec2 rotatedUV = uv - vec2(0.5);
  float angle = (-u_angle + 70.0) * PI / 180.0;
  float cosA = cos(angle);
  float sinA = sin(angle);
  rotatedUV = vec2(rotatedUV.x * cosA - rotatedUV.y * sinA, rotatedUV.x * sinA + rotatedUV.y * cosA) + vec2(0.5);
  float edge = blurEdge3x3(u_image, uv, dudx, dudy, 6.0, img.r);
  edge = pow(edge, 1.6);
  edge *= smoothstep(0.0, 0.4, u_contour);
  float opacity = img.g * getImgFrame(v_imageUV, 0.0);
  float depth = img.r;
  float diagBLtoTR = rotatedUV.x - rotatedUV.y;
  float diagTLtoBR = rotatedUV.x + rotatedUV.y;
  vec3 color1 = mix(vec3(0.98, 0.98, 1.0), vec3(0.9, 0.9, 0.93), u_light);
  vec3 color2 = vec3(0.1, 0.1, 0.1 + 0.1 * smoothstep(0.7, 1.3, diagTLtoBR));
  vec2 gradUV = uv - 0.5 - u_tilt * vec2(0.18, -0.12);
  float dist = length(gradUV + vec2(0.0, 0.2 * diagBLtoTR));
  gradUV = rotate(gradUV, (0.25 - 0.2 * diagBLtoTR) * PI);
  float direction = gradUV.x;
  float bump = pow(1.8 * dist, 1.2);
  bump = 1.0 - bump;
  bump *= pow(uv.y, 0.3);
  float thinStrip1 = 0.12 / cycleWidth * (1.0 - 0.4 * bump);
  float thinStrip2 = 0.07 / cycleWidth * (1.0 + 0.4 * bump);
  float wideStrip = 1.0 - thinStrip1 - thinStrip2;
  float noise = snoise(uv - t);
  edge += (1.0 - edge) * u_distortion * noise;
  direction += diagBLtoTR;
  direction -= 2.0 * noise * diagBLtoTR * (smoothstep(0.0, 1.0, edge) * (1.0 - smoothstep(0.0, 1.0, edge)));
  direction *= mix(1.0, 1.0 - edge, smoothstep(0.5, 1.0, u_contour));
  direction -= 1.7 * edge * smoothstep(0.5, 1.0, u_contour);
  direction += 0.2 * pow(u_contour, 4.0) * (1.0 - smoothstep(0.0, 1.0, edge));
  bump *= clamp(pow(uv.y, 0.1), 0.3, 1.0);
  direction *= 0.1 + (1.1 - edge) * bump;
  direction *= 0.4 + 0.6 * (1.0 - smoothstep(0.5, 1.0, edge));
  direction += 0.18 * (smoothstep(0.1, 0.2, uv.y) * (1.0 - smoothstep(0.2, 0.4, uv.y)));
  direction += 0.03 * (smoothstep(0.1, 0.2, 1.0 - uv.y) * (1.0 - smoothstep(0.2, 0.4, 1.0 - uv.y)));
  direction *= 0.5 + 0.5 * pow(uv.y, 2.0);
  direction *= cycleWidth;
  direction -= t + dot(u_tilt, vec2(0.35, 0.2));
  float colorDispersion = clamp(1.0 - bump, 0.0, 1.0);
  float dispersionRed = colorDispersion;
  dispersionRed += 0.03 * bump * noise;
  dispersionRed += 5.0 * (smoothstep(-0.1, 0.2, uv.y) * (1.0 - smoothstep(0.1, 0.5, uv.y))) * (smoothstep(0.4, 0.6, bump) * (1.0 - smoothstep(0.4, 1.0, bump)));
  dispersionRed -= diagBLtoTR;
  float dispersionBlue = colorDispersion * 1.3;
  dispersionBlue += (smoothstep(0.0, 0.4, uv.y) * (1.0 - smoothstep(0.1, 0.8, uv.y))) * (smoothstep(0.4, 0.6, bump) * (1.0 - smoothstep(0.4, 0.8, bump)));
  dispersionBlue -= 0.2 * edge;
  dispersionRed *= u_shiftRed / 20.0;
  dispersionBlue *= u_shiftBlue / 20.0;
  float softness = 0.05 * u_softness;
  float blur = softness + 0.5 * smoothstep(1.0, 10.0, u_repetition) * smoothstep(0.0, 1.0, edge);
  float smallCanvas = 1.0 - smoothstep(100.0, 500.0, min(u_resolution.x, u_resolution.y));
  blur += smallCanvas * smoothstep(0.0, 1.0, edge);
  float rExtraBlur = softness * (0.05 + 0.1 * (u_shiftRed / 20.0) * bump);
  float gExtraBlur = softness * 0.05 / max(0.001, abs(1.0 - diagBLtoTR));
  vec3 w = vec3(thinStrip1 * cycleWidth, thinStrip2 * cycleWidth, wideStrip);
  w[1] -= 0.02 * smoothstep(0.0, 1.0, edge + bump);
  float stripeR = fract(direction + dispersionRed);
  float r = getColorChanges(color1.r, color2.r, stripeR, w, blur + fwidth(stripeR) + rExtraBlur, bump, u_colorTint.r);
  float stripeG = fract(direction);
  float g = getColorChanges(color1.g, color2.g, stripeG, w, blur + fwidth(stripeG) + gExtraBlur, bump, u_colorTint.g);
  float stripeB = fract(direction - dispersionBlue);
  float b = getColorChanges(color1.b, color2.b, stripeB, w, blur + fwidth(stripeB), bump, u_colorTint.b);
  vec3 sheen = mix(vec3(1.0), u_colorTint.rgb, 0.45 * u_colorTint.a);
  r *= sheen.r;
  g *= sheen.g;
  b *= sheen.b;
  float rim = smoothstep(0.78, 1.0, depth) * u_light;
  r *= 1.0 - rim * 0.62;
  g *= 1.0 - rim * 0.62;
  b *= 1.0 - rim * 0.58;
  float pour = u_reveal * 1.25 - 0.1;
  opacity *= smoothstep(1.0 - pour, 1.15 - pour, depth) * smoothstep(0.0, 0.25, u_reveal);
  vec3 color = vec3(r, g, b) * opacity;
  vec3 back = u_colorBack.rgb * u_colorBack.a;
  color += back * (1.0 - opacity);
  opacity += u_colorBack.a * (1.0 - opacity);
  color += 1.0 / 256.0 * (fract(sin(dot(0.014 * gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453123) - 0.5);
  fragColor = vec4(color, opacity);
}`;

  function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }
  var colorCtx = null;
  function parseColor(value, fallback) {
    if (!colorCtx) colorCtx = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
    if (!colorCtx) return fallback;
    colorCtx.clearRect(0, 0, 1, 1);
    colorCtx.fillStyle = 'rgba(0, 0, 0, 0)';
    colorCtx.fillStyle = String(value);
    colorCtx.fillRect(0, 0, 1, 1);
    var d = colorCtx.getImageData(0, 0, 1, 1).data;
    return [d[0] / 255, d[1] / 255, d[2] / 255, d[3] / 255];
  }
  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      var image = new Image();
      image.crossOrigin = 'anonymous';
      image.onload = function () { resolve(image); };
      image.onerror = function () { reject(new Error('metal: image failed')); };
      image.src = src;
    });
  }
  async function drawImageSource(src) {
    var image = await loadImage(src), vector = /\.svg($|[?#])/i.test(src);
    var width = image.naturalWidth || image.width || MAX_SIDE, height = image.naturalHeight || image.height || MAX_SIDE;
    var longest = Math.max(width, height);
    var fit = vector ? MAX_SIDE / longest : clamp(1024 / longest, 1, MAX_SIDE / longest);
    width = Math.max(1, Math.round(width * fit));
    height = Math.max(1, Math.round(height * fit));
    var canvas = document.createElement('canvas');
    canvas.width = width; canvas.height = height;
    var ctx = canvas.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(image, 0, 0, width, height);
    var data = ctx.getImageData(0, 0, width, height), opaque = true, i;
    for (i = 3; i < data.data.length; i += 4) if (data.data[i] < 250) { opaque = false; break; }
    if (opaque) {
      for (i = 0; i < data.data.length; i += 4) {
        var light = Math.min(data.data[i], data.data[i + 1], data.data[i + 2]);
        data.data[i + 3] = Math.round(clamp((250 - light) / 30, 0, 1) * 255);
      }
      ctx.putImageData(data, 0, 0);
    }
    return canvas;
  }
  function nextTask() {
    return new Promise(function (resolve) {
      var ch = new MessageChannel();
      ch.port1.onmessage = function () { ch.port1.close(); resolve(); };
      ch.port2.postMessage(0);
    });
  }
  function preparePoisson(mask, width, height) {
    var interior = [];
    for (var y = 0; y < height; y++) for (var x = 0; x < width; x++) {
      var i = y * width + x;
      if (!mask[i]) continue;
      var boundary = x === 0 || y === 0 || x === width - 1 || y === height - 1 || !mask[i - 1] || !mask[i + 1] || !mask[i - width] || !mask[i + width] ||
        !mask[i - width - 1] || !mask[i - width + 1] || !mask[i + width - 1] || !mask[i + width + 1];
      if (!boundary) interior.push(i);
    }
    var field = new Float32Array(width * height), red = [], black = [];
    interior.forEach(function (i) { ((i % width) + Math.floor(i / width)) % 2 === 0 ? red.push(i) : black.push(i); });
    function relax(list) {
      for (var k = 0; k < list.length; k++) {
        var i = list[k], sum = field[i + 1] + field[i - 1] + field[i - width] + field[i + width];
        field[i] = 1.9 * ((0.01 + sum) / 4) - 0.9 * field[i];
      }
    }
    function peak() { var top = 0; interior.forEach(function (i) { if (field[i] > top) top = field[i]; }); return top || 1; }
    return { field: field, red: red, black: black, relax: relax, peak: peak };
  }
  async function solvePoisson(mask, width, height, live) {
    var p = preparePoisson(mask, width, height);
    await nextTask(); if (!live()) return null;
    var batch = clamp(Math.floor(RELAX_BUDGET / Math.max(1, p.red.length + p.black.length)), 1, 8);
    for (var it = 0; it < 40; it++) {
      p.relax(p.red); p.relax(p.black);
      if (it % batch === batch - 1 && it < 39) { await nextTask(); if (!live()) return null; }
    }
    return { field: p.field, peak: p.peak() };
  }
  function readMask(source, workW, workH) {
    var small = document.createElement('canvas');
    small.width = workW; small.height = workH;
    var smallCtx = small.getContext('2d', { willReadFrequently: true });
    smallCtx.drawImage(source, 0, 0, workW, workH);
    var d = smallCtx.getImageData(0, 0, workW, workH).data, mask = new Uint8Array(workW * workH);
    for (var i = 0; i < mask.length; i++) mask[i] = d[i * 4 + 3] > 0 ? 1 : 0;
    return { small: small, smallCtx: smallCtx, mask: mask };
  }
  async function drawDepth(work, solved, workW, workH, width, height, live) {
    var mask = work.mask, grad = work.smallCtx.createImageData(workW, workH);
    for (var i = 0; i < mask.length; i++) {
      var p = i * 4, value = mask[i] ? 255 * (1 - solved.field[i] / solved.peak) : 255;
      grad.data[p] = grad.data[p + 1] = grad.data[p + 2] = value;
      grad.data[p + 3] = mask[i] ? 255 : 0;
    }
    work.smallCtx.putImageData(grad, 0, 0);
    var out = document.createElement('canvas');
    out.width = width; out.height = height;
    var o = out.getContext('2d', { willReadFrequently: true });
    o.imageSmoothingEnabled = true; o.imageSmoothingQuality = 'high';
    if (width <= workW || height <= workH) {
      o.drawImage(work.small, 0, 0, workW, workH, 0, 0, width, height);
      return o.getImageData(0, 0, width, height);
    }
    var image = o.createImageData(width, height), rows = Math.max(1, Math.floor(STRIP_PIXELS / width));
    for (var y = 0; y < height; y += rows) {
      var strip = Math.min(rows, height - y);
      o.save(); o.beginPath(); o.rect(0, y, width, strip); o.clip();
      o.drawImage(work.small, 0, 0, workW, workH, 0, 0, width, height);
      o.restore();
      image.data.set(o.getImageData(0, y, width, strip).data, y * width * 4);
      if (y + strip < height) { await nextTask(); if (!live()) return null; }
    }
    return image;
  }
  async function packChannels(result, source, width, height, live) {
    var original = source.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, width, height).data;
    var bounds = [width, height, -1, -1], rows = Math.max(1, Math.floor(STRIP_PIXELS / width));
    for (var y = 0, i = 0; y < height; y++) {
      if (y && y % rows === 0) { await nextTask(); if (!live()) return null; }
      for (var x = 0; x < width; x++, i += 4) {
        var alpha = original[i + 3];
        if (alpha === 0) { result.data[i] = 255; result.data[i + 1] = 0; }
        else {
          result.data[i] = result.data[i + 3] === 0 ? 0 : result.data[i];
          result.data[i + 1] = alpha;
          if (x < bounds[0]) bounds[0] = x;
          if (x > bounds[2]) bounds[2] = x;
          if (y < bounds[1]) bounds[1] = y;
          bounds[3] = y;
        }
        result.data[i + 2] = 255; result.data[i + 3] = 255;
      }
    }
    return bounds;
  }
  async function processShape(source, live) {
    await nextTask(); if (!live()) return null;
    var width = source.width, height = source.height, fit = WORKING_SIZE / Math.min(width, height);
    var workW = Math.max(2, Math.round(width * fit)), workH = Math.max(2, Math.round(height * fit));
    var work = readMask(source, workW, workH);
    await nextTask(); if (!live()) return null;
    var solved = await solvePoisson(work.mask, workW, workH, live); if (!solved) return null;
    await nextTask(); if (!live()) return null;
    var image = await drawDepth(work, solved, workW, workH, width, height, live); if (!image) return null;
    await nextTask(); if (!live()) return null;
    var bounds = await packChannels(image, source, width, height, live); if (!bounds) return null;
    return { image: image, bounds: bounds };
  }
  function compile(gl, type, src) {
    var sh = gl.createShader(type); if (!sh) return null;
    gl.shaderSource(sh, src); gl.compileShader(sh); return sh;
  }

  function mount(container) {
    var ds = container.dataset, num = function (k, d) { var v = parseFloat(ds[k]); return isNaN(v) ? d : v; };
    var s = {
      tint: parseColor(ds.color || getComputedStyle(container).getPropertyValue('--white').trim() || '#ffffff', [1, 1, 1, 1]), back: [0, 0, 0, 0],
      density: clamp(num('density', 2), 0.5, 12), softness: clamp(num('softness', 0.1), 0, 1), dispersion: clamp(num('dispersion', 0.3), -1, 1),
      distortion: clamp(num('distortion', 0.07), 0, 1), edgeBend: clamp(num('edgeBend', 0.6), 0, 1), angle: num('angle', 70), speed: num('speed', 1),
      scale: Math.max(0.05, num('scale', 0.6)), rotation: num('rotation', 0), mouseTilt: clamp(num('mouseTilt', 0.5), 0, 1.5), lightMode: 'light' in ds
    };
    var canvas = document.createElement('canvas');
    canvas.className = 'metal-canvas';
    canvas.setAttribute('aria-hidden', 'true');
    var gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false });
    if (!gl) return; // fallback image stays
    container.appendChild(canvas);
    var vertex = compile(gl, gl.VERTEX_SHADER, VERTEX), fragment = compile(gl, gl.FRAGMENT_SHADER, FRAGMENT), program = gl.createProgram();
    gl.attachShader(program, vertex); gl.attachShader(program, fragment); gl.linkProgram(program);
    gl.deleteShader(vertex); gl.deleteShader(fragment);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) { canvas.remove(); return; }
    gl.useProgram(program);
    var u = {}, count = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS);
    for (var i = 0; i < count; i++) { var info = gl.getActiveUniform(program, i); if (info) u[info.name] = gl.getUniformLocation(program, info.name); }
    gl.uniform1i(u.u_image, 0);
    var vao = gl.createVertexArray(), buffer = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    var texture = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);

    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var st = { raf: 0, last: 0, time: 0, visible: true, has: false, aspect: 1, iw: 1, ih: 1, bounds: null, w: 0, h: 0,
      revealStart: -1, reveal: reduce || 'instant' in ds ? 1 : 0, tx: 0, ty: 0, vx: 0, vy: 0, gx: 0, gy: 0 };

    function resize() {
      var r = container.getBoundingClientRect(), ratio = Math.max(Math.min(window.devicePixelRatio || 1, 2), 2);
      var px = r.width * r.height * ratio * ratio;
      if (px > MAX_PIXELS) ratio *= Math.sqrt(MAX_PIXELS / px);
      var w = Math.max(1, Math.round(r.width * ratio)), h = Math.max(1, Math.round(r.height * ratio));
      if (w === st.w && h === st.h) return;
      st.w = canvas.width = w; st.h = canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    function markBox() {
      var b = st.bounds; if (!b || b[2] < b[0]) return null;
      var boxH = Math.min(st.w / st.aspect, st.h) * s.scale, turn = s.rotation * Math.PI / 180, c = Math.cos(turn), sn = Math.sin(turn);
      var L = Infinity, R = -Infinity, B = Infinity, T = -Infinity;
      for (var k = 0; k < 4; k++) {
        var uu = (k & 1 ? b[2] + 1 : b[0]) / st.iw, vv = (k & 2 ? b[3] + 1 : b[1]) / st.ih, x = (uu - 0.5) * st.aspect, y = 0.5 - vv;
        var px = (c * x + sn * y) * boxH + st.w / 2, py = (c * y - sn * x) * boxH + st.h / 2;
        L = Math.min(L, px); R = Math.max(R, px); B = Math.min(B, py); T = Math.max(T, py);
      }
      var m = 8 + 2 * boxH / st.ih;
      var x0 = Math.max(0, Math.floor((L - m) / 2) * 2), y0 = Math.max(0, Math.floor((B - m) / 2) * 2);
      var x1 = Math.min(st.w, Math.ceil((R + m) / 2) * 2), y1 = Math.min(st.h, Math.ceil((T + m) / 2) * 2);
      return [x0, y0, Math.max(0, x1 - x0), Math.max(0, y1 - y0)];
    }
    function draw() {
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      if (!st.has) return;
      gl.useProgram(program);
      gl.uniform2f(u.u_resolution, st.w, st.h); gl.uniform1f(u.u_time, st.time); gl.uniform1f(u.u_imageAspect, st.aspect);
      gl.uniform1f(u.u_scale, s.scale); gl.uniform1f(u.u_rotation, s.rotation);
      gl.uniform4f(u.u_colorBack, 0, 0, 0, 0); gl.uniform4f(u.u_colorTint, s.tint[0], s.tint[1], s.tint[2], s.tint[3]);
      gl.uniform1f(u.u_softness, s.softness); gl.uniform1f(u.u_repetition, s.density);
      gl.uniform1f(u.u_shiftRed, s.dispersion); gl.uniform1f(u.u_shiftBlue, s.dispersion);
      gl.uniform1f(u.u_distortion, s.distortion); gl.uniform1f(u.u_contour, s.edgeBend); gl.uniform1f(u.u_angle, s.angle);
      gl.uniform2f(u.u_tilt, st.tx, st.ty); gl.uniform1f(u.u_reveal, st.reveal); gl.uniform1f(u.u_light, s.lightMode ? 1 : 0);
      var box = markBox();
      if (box && (box[2] === 0 || box[3] === 0)) return;
      gl.bindVertexArray(vao);
      if (box) { gl.enable(gl.SCISSOR_TEST); gl.scissor(box[0], box[1], box[2], box[3]); }
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      if (box) gl.disable(gl.SCISSOR_TEST);
    }
    function frame(now) {
      st.raf = 0;
      var dt = st.last ? Math.min(0.05, (now - st.last) / 1000) : 1 / 60;
      st.last = now;
      var moving = !reduce && s.speed !== 0;
      if (moving) st.time += dt * s.speed;
      var busy = moving;
      if (st.reveal < 1 && st.has) {
        if (st.revealStart < 0) st.revealStart = now;
        var pr = clamp((now - st.revealStart) / 1600, 0, 1);
        st.reveal = 1 - Math.pow(1 - pr, 3);
        if (moving) st.time += dt * 2.4 * Math.pow(1 - pr, 2);
        busy = true;
      }
      var steps = Math.max(1, Math.ceil(dt / (1 / 240))), h = dt / steps;
      for (var k = 0; k < steps; k++) {
        st.vx += (60 * (st.gx * s.mouseTilt - st.tx) - 14 * st.vx) * h;
        st.vy += (60 * (st.gy * s.mouseTilt - st.ty) - 14 * st.vy) * h;
        st.tx += st.vx * h; st.ty += st.vy * h;
      }
      if (Math.abs(st.gx * s.mouseTilt - st.tx) > 5e-4 || Math.abs(st.gy * s.mouseTilt - st.ty) > 5e-4 || Math.abs(st.vx) + Math.abs(st.vy) > 5e-4) busy = true;
      draw();
      if (busy && st.visible) st.raf = requestAnimationFrame(frame); else st.last = 0;
    }
    function wake() { if (!st.raf && st.visible) st.raf = requestAnimationFrame(frame); }

    container.addEventListener('pointermove', function (e) {
      var r = container.getBoundingClientRect();
      st.gx = clamp((e.clientX - r.left) / r.width * 2 - 1, -1.2, 1.2);
      st.gy = clamp((e.clientY - r.top) / r.height * 2 - 1, -1.2, 1.2);
      wake();
    });
    container.addEventListener('pointerleave', function () { st.gx = st.gy = 0; wake(); });
    new ResizeObserver(function () { resize(); draw(); }).observe(container);
    new IntersectionObserver(function (es) { st.visible = es.some(function (e) { return e.isIntersecting; }); if (st.visible) wake(); }).observe(container);
    canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); cancelAnimationFrame(st.raf); st.visible = false; container.classList.remove('on'); });

    resize();
    drawImageSource(ds.src)
      .then(function (c) { return processShape(c, function () { return true; }); })
      .then(function (shape) {
        if (!shape) return;
        var d = shape.image;
        gl.bindTexture(gl.TEXTURE_2D, texture);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, d);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
        st.aspect = d.width / d.height; st.iw = d.width; st.ih = d.height; st.bounds = shape.bounds; st.has = true;
        container.classList.add('on'); // hides the fallback image
        draw(); wake();
      })
      .catch(function () { canvas.remove(); });
  }

  // start each one when it first comes near the viewport, so the landing page's first paint stays light
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); mount(e.target); } });
  }, { rootMargin: '200px' });
  document.querySelectorAll('.metal[data-src]').forEach(function (el) { io.observe(el); });
})();
