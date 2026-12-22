// The small engine for the RetroPie and Linux handhelds: window, picture, sound mixer, controllers. It is a Node addon.
// Only needs SDL2 and OpenGL ES 2 on the device. Build it on the device: see README.md in this folder
#include <node_api.h>
#include <SDL2/SDL.h>
#include <SDL2/SDL_opengles2.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#define ARGS(n) size_t argc = n; napi_value a[n]; napi_get_cb_info(env, info, &argc, a, NULL, NULL)
static double num(napi_env e, napi_value v) { double d = 0; napi_get_value_double(e, v, &d); return d; }
static napi_value mk(napi_env e, double d) { napi_value v; napi_create_double(e, d, &v); return v; }
static napi_value str(napi_env e, const char* s) { napi_value v; napi_create_string_utf8(e, s, NAPI_AUTO_LENGTH, &v); return v; }

// ---------------------------------------------------------------- picture
static SDL_Window* win; static SDL_GLContext gl; static GLuint prog, tex; static int tw, th, sw, sh, vsync; static GLint uSize, uScale; static double edge = 0; static int oldTv; static Uint64 lastT;
static const char* VS = "attribute vec2 p; varying vec2 v; uniform vec2 scale; void main(){ v = vec2(p.x * .5 + .5, .5 - p.y * .5); gl_Position = vec4(p * scale, 0., 1.); }";
// sharp pixels, but soft on the line between two pixels, so every pixel looks the same size
static const char* FS = "precision highp float; varying vec2 v; uniform sampler2D t; uniform vec4 size; void main(){ vec2 px = v * size.xy, f = fract(px) - .5, r = .5 - .5 / size.zw; vec2 q = (f - clamp(f, -r, r)) * size.zw + .5; gl_FragColor = vec4(texture2D(t, (floor(px) + q) / size.xy).%s, 1.); }";
static GLuint sh1(GLenum k, const char* s) { GLuint h = glCreateShader(k); glShaderSource(h, 1, &s, NULL); glCompileShader(h); GLint ok; glGetShaderiv(h, GL_COMPILE_STATUS, &ok); if (!ok) { char b[500]; glGetShaderInfoLog(h, 500, NULL, b); fprintf(stderr, "shader: %s\n", b); } return h; }
static napi_value Open(napi_env env, napi_callback_info info) {     // open(edge, windowed, blueFirst, oldTv) -> text about the screen
  ARGS(4); oldTv = num(env, a[3]) > 0; char fs[600]; snprintf(fs, sizeof fs, FS, num(env, a[2]) > 0 ? "bgr" : "rgb"); edge = num(env, a[0]); int windowed = num(env, a[1]) > 0; char msg[300];
  SDL_SetHint(SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS, "1");
  if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER)) { napi_throw_error(env, NULL, SDL_GetError()); return NULL; }
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_ES); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 2); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 0);
  // each device has its own picture types: try them one by one
  static const int T[][4] = {{0, 0, 0, 0}, {8, 8, 8, 0}, {8, 8, 8, 8}, {5, 6, 5, 0}}; char why[400] = "";
  for (int i = 0; i < 4 && !gl; i++) {
    if (i) { SDL_GL_SetAttribute(SDL_GL_RED_SIZE, T[i][0]); SDL_GL_SetAttribute(SDL_GL_GREEN_SIZE, T[i][1]); SDL_GL_SetAttribute(SDL_GL_BLUE_SIZE, T[i][2]); SDL_GL_SetAttribute(SDL_GL_ALPHA_SIZE, T[i][3]); SDL_GL_SetAttribute(SDL_GL_DEPTH_SIZE, i == 1 ? 16 : 0); }
    win = SDL_CreateWindow("Slop Smashers", SDL_WINDOWPOS_UNDEFINED, SDL_WINDOWPOS_UNDEFINED, 960, 720, SDL_WINDOW_OPENGL | (windowed ? 0 : SDL_WINDOW_FULLSCREEN_DESKTOP));
    if (win && (gl = SDL_GL_CreateContext(win))) break; size_t l = strlen(why); snprintf(why + l, sizeof why - l, "[type %d: %s] ", i, SDL_GetError()); if (win) { SDL_DestroyWindow(win); win = NULL; }
  }
  if (!gl) { napi_throw_error(env, NULL, why); return NULL; }
  vsync = SDL_GL_SetSwapInterval(1) == 0; SDL_ShowCursor(0); SDL_GL_GetDrawableSize(win, &sw, &sh);
  prog = glCreateProgram(); glAttachShader(prog, sh1(GL_VERTEX_SHADER, VS)); glAttachShader(prog, sh1(GL_FRAGMENT_SHADER, fs)); glBindAttribLocation(prog, 0, "p"); glLinkProgram(prog); glUseProgram(prog); uSize = glGetUniformLocation(prog, "size"); uScale = glGetUniformLocation(prog, "scale");
  glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex); for (int i = 0; i < 2; i++) { glTexParameteri(GL_TEXTURE_2D, i ? GL_TEXTURE_MIN_FILTER : GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, i ? GL_TEXTURE_WRAP_S : GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); }
  SDL_DisplayMode m = {0}; SDL_GetCurrentDisplayMode(0, &m); snprintf(msg, sizeof msg, "%s %dx%d %d Hz, %s, vsync %d", SDL_GetCurrentVideoDriver(), sw, sh, m.refresh_rate, (const char*)glGetString(GL_RENDERER), vsync); return str(env, msg);
}
static napi_value Present(napi_env env, napi_callback_info info) {     // present(pixels, w, h)
  ARGS(3); void* px; size_t len; napi_get_buffer_info(env, a[0], &px, &len); int w = num(env, a[1]), h = num(env, a[2]); if (!win || len < (size_t)w * h * 4) return NULL;
  glClearColor(0, 0, 0, 1); glClear(GL_COLOR_BUFFER_BIT); glBindTexture(GL_TEXTURE_2D, tex);
  if (w != tw || h != th) { glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, px); tw = w; th = h; } else glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, px);
  // an old TV shows 720 x 480 dots on a 4:3 screen: fill it. Other screens: keep the 4:3 shape
  double W = sw, H = sh; if (!oldTv) { if (W / H > 4. / 3) W = H * 4 / 3; else H = W * 3 / 4; } W *= 1 - edge * 2; H *= 1 - edge * 2;
  glViewport(0, 0, sw, sh); glUniform2f(uScale, W / sw, H / sh); glUniform4f(uSize, w, h, fmax(1, W / w), fmax(1, H / h)); static const GLfloat q[] = {-1, -1, 1, -1, -1, 1, 1, 1}; glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, q); glEnableVertexAttribArray(0); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); SDL_GL_SwapWindow(win);
  Uint64 f = SDL_GetPerformanceFrequency(), n = SDL_GetPerformanceCounter(); double ms = (n - lastT) * 1000. / f; if (ms < 14 && lastT) { SDL_Delay((Uint32)(16.6 - ms)); n = SDL_GetPerformanceCounter(); } lastT = n; return NULL;     // a screen that does not wait: we wait
}
static napi_value SetEdge(napi_env env, napi_callback_info info) { ARGS(1); edge = num(env, a[0]); return NULL; }

// ---------------------------------------------------------------- sound: one song + many short sounds, 32000 Hz stereo
#define RATE 32000
#define VOICES 24
typedef struct { const int16_t* d; size_t n, l0, l1, pos; float g, dg; int wait, on; } Song;      // n, l0, l1, pos in stereo frames
typedef struct { const int16_t* d; size_t n, pos; float g; } Voice;
static SDL_AudioDeviceID dev; static Song cur, old; static Voice vo[VOICES]; static float songVol, songNow, sfxVol = 1, master = 1.5f; static int peak; static napi_ref keep[64]; static int nkeep;
static void songMix(Song* s, float* o, int n) {
  if (!s->on) return; for (int i = 0; i < n; i++) { if (s->wait > 0) { s->wait--; continue; } o[i * 2] += s->d[s->pos * 2] * s->g; o[i * 2 + 1] += s->d[s->pos * 2 + 1] * s->g; s->g += s->dg; if (s->g <= 0) { s->on = 0; return; } if (s->g > 1) s->g = 1; if (++s->pos >= (s->l1 ? s->l1 : s->n)) { if (s->l1) s->pos = s->l0; else { s->on = 0; return; } } }
}
static void mix(void* u, Uint8* out, int bytes) { (void)u;
  int n = bytes / 4; int16_t* q = (int16_t*)out; static float b[8192]; if (n > 4096) n = 4096; memset(b, 0, n * 8); songMix(&cur, b, n); songMix(&old, b, n);
  for (int i = 0; i < n * 2; i += 2) { songNow += (songVol - songNow) * .0005f; b[i] *= songNow; b[i + 1] *= songNow; }
  for (int k = 0; k < VOICES; k++) { Voice* v = &vo[k]; if (!v->d) continue; for (int i = 0; i < n && v->pos < v->n; i++, v->pos++) { float x = v->d[v->pos] * v->g * sfxVol; b[i * 2] += x; b[i * 2 + 1] += x; } if (v->pos >= v->n) v->d = NULL; }
  for (int i = 0; i < n * 2; i++) { float x = b[i] * master / 32768.f, y = fabsf(x); if (y > .6f) { y = .6f + .38f * tanhf((y - .6f) / .38f); x = x < 0 ? -y : y; } int s = (int)(x * 32767); q[i] = s; if (abs(s) > peak) peak = abs(s); }
}
static napi_value Sound(napi_env env, napi_callback_info info) { (void)info; SDL_AudioSpec w = {0}, g; w.freq = RATE; w.format = AUDIO_S16SYS; w.channels = 2; w.samples = 512; w.callback = mix; if (SDL_InitSubSystem(SDL_INIT_AUDIO) || !(dev = SDL_OpenAudioDevice(NULL, 0, &w, &g, 0))) return str(env, SDL_GetError()); SDL_PauseAudioDevice(dev, 0); return str(env, SDL_GetCurrentAudioDriver()); }
static const int16_t* hold(napi_env env, napi_value v, size_t* n) { void* p; size_t len; napi_get_buffer_info(env, v, &p, &len); *n = len / 2; bool same = false; for (int i = 0; i < nkeep; i++) { napi_value o; napi_get_reference_value(env, keep[i], &o); napi_strict_equals(env, o, v, &same); if (same) return p; } if (nkeep < 64) napi_create_reference(env, v, 1, &keep[nkeep++]); return p; }
static napi_value PlaySong(napi_env env, napi_callback_info info) {      // playSong(buffer, loop start s, loop end s, wait s): the song before it fades out
  ARGS(4); size_t n; const int16_t* d = hold(env, a[0], &n); SDL_LockAudioDevice(dev); if (cur.on) { old = cur; old.dg = -1.f / (RATE * .12f); } memset(&cur, 0, sizeof cur); cur.d = d; cur.n = n / 2; cur.l0 = num(env, a[1]) * RATE; cur.l1 = num(env, a[2]) * RATE; if (cur.l1 > cur.n) cur.l1 = cur.n; cur.wait = num(env, a[3]) * RATE; cur.g = 1; cur.on = 1; SDL_UnlockAudioDevice(dev); return NULL; }
static napi_value StopSong(napi_env env, napi_callback_info info) { ARGS(1); SDL_LockAudioDevice(dev); cur.dg = -1.f / (RATE * fmax(.01, num(env, a[0]))); SDL_UnlockAudioDevice(dev); return NULL; }
static napi_value Volume(napi_env env, napi_callback_info info) { ARGS(2); songVol = num(env, a[0]); sfxVol = num(env, a[1]); return NULL; }
static napi_value Play(napi_env env, napi_callback_info info) {      // play(buffer, first sample, samples, loudness)
  ARGS(4); size_t n; const int16_t* d = hold(env, a[0], &n); size_t at = num(env, a[1]), len = num(env, a[2]); if (at + len > n) return NULL; SDL_LockAudioDevice(dev); int b = 0; for (int k = 0; k < VOICES; k++) { if (!vo[k].d) { b = k; break; } if (vo[k].n - vo[k].pos < vo[b].n - vo[b].pos) b = k; } vo[b] = (Voice){d + at, len, 0, num(env, a[3])}; SDL_UnlockAudioDevice(dev); return NULL; }
static napi_value Peak(napi_env env, napi_callback_info info) { (void)info; int p = peak; peak = 0; return mk(env, p / 32768.); }

// ---------------------------------------------------------------- keys and controllers
static SDL_Joystick* js[8]; static SDL_GameController* gc[8]; static int id[8];
static void add(int i) { SDL_Joystick* j = SDL_JoystickOpen(i); if (!j) return; int inst = SDL_JoystickInstanceID(j); for (int k = 0; k < 8; k++) if (js[k] && id[k] == inst) return; for (int k = 0; k < 8; k++) if (!js[k]) { js[k] = j; id[k] = inst; gc[k] = SDL_IsGameController(i) ? SDL_GameControllerOpen(i) : NULL; return; } }
static void drop(int inst) { for (int k = 0; k < 8; k++) if (js[k] && id[k] == inst) { if (gc[k]) SDL_GameControllerClose(gc[k]); SDL_JoystickClose(js[k]); js[k] = NULL; gc[k] = NULL; } }
static napi_value Poll(napi_env env, napi_callback_info info) {      // -> list of [scancode, 1 down / 0 up], or ['quit'], ['pads']
  (void)info; napi_value L, x; napi_create_array(env, &L); uint32_t n = 0; SDL_Event e;
  while (SDL_PollEvent(&e)) { napi_value v = NULL; if ((e.type == SDL_KEYDOWN && !e.key.repeat) || e.type == SDL_KEYUP) { napi_create_array(env, &v); napi_set_element(env, v, 0, mk(env, e.key.keysym.scancode)); napi_set_element(env, v, 1, mk(env, e.type == SDL_KEYDOWN)); } else if (e.type == SDL_QUIT || e.type == SDL_JOYDEVICEADDED || e.type == SDL_JOYDEVICEREMOVED) { if (e.type == SDL_JOYDEVICEADDED) add(e.jdevice.which); if (e.type == SDL_JOYDEVICEREMOVED) drop(e.jdevice.which); napi_create_array(env, &v); x = str(env, e.type == SDL_QUIT ? "quit" : "pads"); napi_set_element(env, v, 0, x); } if (v) napi_set_element(env, L, n++, v); }
  return L;
}
static napi_value Pads(napi_env env, napi_callback_info info) {      // -> for each controller: {name, guid, known}
  (void)info; napi_value L; napi_create_array(env, &L); for (int k = 0; k < 8; k++) { napi_value o; if (!js[k]) { napi_get_null(env, &o); napi_set_element(env, L, k, o); continue; } char g[40]; SDL_JoystickGetGUIDString(SDL_JoystickGetGUID(js[k]), g, 40); const char* nm = SDL_JoystickName(js[k]); napi_create_object(env, &o); napi_set_named_property(env, o, "name", str(env, nm ? nm : "?")); napi_set_named_property(env, o, "guid", str(env, g)); napi_set_named_property(env, o, "known", mk(env, gc[k] != NULL)); napi_set_element(env, L, k, o); } return L; }
static napi_value Read(napi_env env, napi_callback_info info) {      // read(Float32Array 8 x 64): 0..31 raw buttons, 32..39 raw axes, 40..43 raw hats, 44..60 standard buttons, 61 62 standard stick
  ARGS(1); float* f; size_t len; napi_typedarray_type ty; napi_value ab; size_t off; napi_get_typedarray_info(env, a[0], &ty, &len, (void**)&f, &ab, &off); if (len < 512) return NULL; memset(f, 0, 512 * 4); SDL_JoystickUpdate();
  static const int B[17] = {SDL_CONTROLLER_BUTTON_A, SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_X, SDL_CONTROLLER_BUTTON_Y, SDL_CONTROLLER_BUTTON_LEFTSHOULDER, SDL_CONTROLLER_BUTTON_RIGHTSHOULDER, -1, -2, SDL_CONTROLLER_BUTTON_BACK, SDL_CONTROLLER_BUTTON_START, SDL_CONTROLLER_BUTTON_LEFTSTICK, SDL_CONTROLLER_BUTTON_RIGHTSTICK, SDL_CONTROLLER_BUTTON_DPAD_UP, SDL_CONTROLLER_BUTTON_DPAD_DOWN, SDL_CONTROLLER_BUTTON_DPAD_LEFT, SDL_CONTROLLER_BUTTON_DPAD_RIGHT, SDL_CONTROLLER_BUTTON_GUIDE};
  for (int k = 0; k < 8; k++) if (js[k]) { float* p = f + k * 64; int n = SDL_JoystickNumButtons(js[k]); for (int i = 0; i < n && i < 32; i++) p[i] = SDL_JoystickGetButton(js[k], i); n = SDL_JoystickNumAxes(js[k]); for (int i = 0; i < n && i < 8; i++) p[32 + i] = SDL_JoystickGetAxis(js[k], i) / 32767.f; n = SDL_JoystickNumHats(js[k]); for (int i = 0; i < n && i < 4; i++) p[40 + i] = SDL_JoystickGetHat(js[k], i);
    if (gc[k]) { for (int i = 0; i < 17; i++) p[44 + i] = B[i] >= 0 ? SDL_GameControllerGetButton(gc[k], B[i]) : SDL_GameControllerGetAxis(gc[k], B[i] == -1 ? SDL_CONTROLLER_AXIS_TRIGGERLEFT : SDL_CONTROLLER_AXIS_TRIGGERRIGHT) > 12000; p[61] = SDL_GameControllerGetAxis(gc[k], SDL_CONTROLLER_AXIS_LEFTX) / 32767.f; p[62] = SDL_GameControllerGetAxis(gc[k], SDL_CONTROLLER_AXIS_LEFTY) / 32767.f; } }
  return NULL;
}
static napi_value Close(napi_env env, napi_callback_info info) { (void)env; (void)info; if (dev) SDL_CloseAudioDevice(dev); if (gl) SDL_GL_DeleteContext(gl); if (win) SDL_DestroyWindow(win); SDL_Quit(); return NULL; }
static napi_value Init(napi_env env, napi_value ex) {
  struct { const char* n; napi_callback f; } F[] = {{"open", Open}, {"present", Present}, {"setEdge", SetEdge}, {"sound", Sound}, {"playSong", PlaySong}, {"stopSong", StopSong}, {"volume", Volume}, {"play", Play}, {"peak", Peak}, {"poll", Poll}, {"pads", Pads}, {"read", Read}, {"close", Close}};
  for (size_t i = 0; i < sizeof F / sizeof *F; i++) { napi_value v; napi_create_function(env, F[i].n, NAPI_AUTO_LENGTH, F[i].f, NULL, &v); napi_set_named_property(env, ex, F[i].n, v); } return ex;
}
NAPI_MODULE(ssengine, Init)
