
using System.Numerics;
using SColor = System.Drawing.Color;

using SDL_Sharp;

// Limitation
const int MAX_ITER = 100;

// Inital View
double XMIN = -2.0, XMAX = 2.0;
double YMIN = -1.5, YMAX = 1.5;

// Video Settings
int[] SIZE = [800, 600];
uint TARGET_FPS = 16;

// Caculate Values
uint FRAME_TIME = 1000 / TARGET_FPS;

// Caculate State
double exponent = 2.0;

byte[] pixels = new byte[SIZE[0] * SIZE[1] * 4];

var frameCount = 0;

var dragSX = 0;
var dragSY = 0;
var dragEX = 0;
var dragEY = 0;

var dragState = DragState.None;

double xmin = XMIN;
double xmax = XMAX;
double ymin = YMIN;
double ymax = YMAX;

var autoEvent = new AutoResetEvent(false);

var caculating = false;

// Caculate Task
var task = Task.Run(() =>
{
    int width = SIZE[0];
    int height = SIZE[1];

    while (true)
    {
        var count = frameCount;

        Console.WriteLine($"Start Caculate X Min {xmin} X Max {xmax} Y Min {ymin} Y Max {ymax}");

        caculating = true;
        Parallel.For(0, height, y =>
        {
            for (int x = 0; x < width; x++)
            {
                long idx = GetIDX(x, y);
                pixels[idx + 3] = 255;

                Complex z0 = new(0, 0);
                Complex c = new(MapPos(x, width, xmin, xmax), MapPos(y, height, ymin, ymax));

                int iter = IterateFractal(z0, c, exponent);

                var color = IterToColor(iter);

                pixels[idx + 0] = color.R;
                pixels[idx + 1] = color.G;
                pixels[idx + 2] = color.B;
            }
        });
        caculating = false;

        Console.WriteLine("Caculate done!");

        autoEvent.WaitOne();

        if (dragState == DragState.Dragged)
        {
            dragState = DragState.None;
            var nxmin = MapPos(dragSX, width, xmin, xmax);
            var nymin = MapPos(dragSY, height, ymin, ymax);
            var nxmax = MapPos(dragEX, width, xmin, xmax);
            var nymax = MapPos(dragEY, height, ymin, ymax);

            xmin = nxmin;
            ymin = nymin;
            xmax = nxmax;
            ymax = nymax;
            Console.WriteLine($"Set view to X Min {xmin} X Max {xmax} Y Min {ymin} Y Max {ymax}");
        }
    }
});

// Video
SDLWarp(() => SDL.Init(SdlInitFlags.Video));

Window window = SDL.CreateWindow("Mandelbrot 分形", SDL.WINDOWPOS_UNDEFINED, SDL.WINDOWPOS_UNDEFINED, SIZE[0], SIZE[1], WindowFlags.Shown);

Renderer renderer = SDL.CreateRenderer(window, -1, RendererFlags.Accelerated | RendererFlags.PresentVsync);

var texture = SDL.CreateTexture(renderer, 376840196, TextureAccess.Streaming, SIZE[0], SIZE[1]); // format: RGBA8888

// Video state

var running = true;

var mouseX = 0;
var mouseY = 0;

// Video Update
var stopwatch = System.Diagnostics.Stopwatch.StartNew();

while (running)
{
    while (SDL.PollEvent(out Event e) != 0)
    {
        switch (e.Type)
        {
            case EventType.Quit:
                running = false;

                break;
            case EventType.MouseMotion:
                mouseX = e.Motion.X;
                mouseY = e.Motion.Y;

                break;
            case EventType.MouseButtonDown:
                if (caculating) break;
                dragSX = mouseX;
                dragSY = mouseY;

                dragState = DragState.Dragging;

                break;
            case EventType.MouseButtonUp:
                dragEX = mouseX;
                dragEY = mouseY;

                if (dragState == DragState.Dragging)
                {
                    dragState = DragState.Dragged;
                    autoEvent.Set();
                }

                break;
            case EventType.KeyDown:  // 按键按下
                switch (e.Keyboard.Keysym.Sym)
                {
                    case Keycode.R:
                        if (caculating) break;

                        xmin = XMIN;
                        xmax = XMAX;
                        ymin = YMIN;
                        ymax = YMAX;

                        Console.WriteLine($"Reset view to X Min {xmin} X Max {xmax} Y Min {ymin} Y Max {ymax}");

                        autoEvent.Set();

                        break;
                }
                break;
        }

    }

    unsafe
    {
        fixed (byte* p = pixels)
        {
            _ = SDL.UpdateTexture(texture, null, p, SIZE[0] * 4);
        }
        SDLWarp(() => SDL.RenderCopy(renderer, texture, null, null));
    }

    SDLWarp(() => SDL.SetRenderDrawColor(renderer, 255, 0, 255, 255));

    SDLWarp(() => SDL.RenderDrawLine(renderer, SIZE[0] >> 1, 0, SIZE[0] >> 1, SIZE[1]));
    SDLWarp(() => SDL.RenderDrawLine(renderer, 0, SIZE[1] >> 1, SIZE[0], SIZE[1] >> 1));

    if (dragState == DragState.Dragging)
    {
        SDLWarp(() => SDL.SetRenderDrawColor(renderer, 0, 0, 255, 255));

        SDLWarp(() => SDL.RenderDrawLine(renderer, dragSX, dragSY, mouseX, dragSY));
        SDLWarp(() => SDL.RenderDrawLine(renderer, dragSX, dragSY, dragSX, mouseY));
        SDLWarp(() => SDL.RenderDrawLine(renderer, dragSX, mouseY, mouseX, mouseY));
        SDLWarp(() => SDL.RenderDrawLine(renderer, mouseX, dragSY, mouseX, mouseY));

        SDLWarp(() => SDL.SetRenderDrawColor(renderer, 0, 255, 0, 255));

        SDLWarp(() => SDL.RenderDrawLine(renderer, dragSX, (dragSY + mouseY) / 2, mouseX, (dragSY + mouseY) / 2));
        SDLWarp(() => SDL.RenderDrawLine(renderer, (dragSX + mouseX) / 2, dragSY, (dragSX + mouseX) / 2, mouseY));
    }

    SDL.RenderPresent(renderer);

    var elsapsed = stopwatch.ElapsedMilliseconds;
    var sleepTime = FRAME_TIME - elsapsed;

    if (sleepTime > 0)
        Thread.Sleep((int)sleepTime);

    frameCount++;

    stopwatch.Restart();
}

SDL.DestroyRenderer(renderer);
SDL.DestroyWindow(window);
SDL.Quit();

// Utils

long GetIDX(int x, int y) => (y * SIZE[0] + x) * 4;

static void SDLWarp(Func<int> func)
{
    int hr = func();
    if (hr < 0)
        throw new Exception("SDL function failed: " + SDL.GetError());
}

double Transform(double value, double sl, double sr, double el, double er) =>
    el + (value - sl) * (er - el) / sr;

double MapPos(int x, int screen, double min, double max) => Transform(x, 0, screen, min, max);

int IterateFractal(Complex z0, Complex c, double exponent, int maxIter = MAX_ITER)
{
    Complex z = z0;
    int iter = 0;

    while (iter < maxIter)
    {
        z = Complex.Pow(z, exponent) + c;

        if (z.Magnitude > 2.0)
            break;

        iter++;
    }

    return iter;
}

SColor IterToColor(int iter, int maxIter = MAX_ITER)
{
    if (iter >= maxIter)
        return SColor.Black;

    double t = (double)iter / maxIter; // [0,1]
    double hue = 360.0 * t;
    double saturation = 1.0;
    double value = 1.0;

    return ColorFromHSV(hue, saturation, value);
}

SColor ColorFromHSV(double hue, double saturation, double value)
{
    int hi = (int)(hue / 60) % 6;
    double f = hue / 60 - Math.Floor(hue / 60);
    value *= 255;
    int v = (int)value;
    int p = (int)(value * (1 - saturation));
    int q = (int)(value * (1 - f * saturation));
    int t = (int)(value * (1 - (1 - f) * saturation));

    return hi switch
    {
        0 => SColor.FromArgb(v, t, p),
        1 => SColor.FromArgb(q, v, p),
        2 => SColor.FromArgb(p, v, t),
        3 => SColor.FromArgb(p, q, v),
        4 => SColor.FromArgb(t, p, v),
        5 => SColor.FromArgb(v, p, q),
        _ => SColor.Black
    };
}

enum DragState {
    None, Dragging, Dragged
}