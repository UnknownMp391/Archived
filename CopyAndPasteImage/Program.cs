using System;
using System.IO;
using System.Collections.Generic;
using System.Collections.Concurrent;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Diagnostics;
using System.Runtime.InteropServices;

using System.Drawing;
using System.Drawing.Imaging;

using Newtonsoft.Json;

class ImageEntry
{
    public string FileName { get; set; }
    public Color AverageColor { get; set; }
}

struct CIELabColor
{
    public double L { get; }
    public double A { get; }
    public double B { get; }

    public CIELabColor(double l, double a, double b)
    {
        L = l;
        A = a;
        B = b;
    }

    public override string ToString()
        => $"Lab(L={L:F2}, a={A:F2}, b={B:F2})";

    // 计算颜色差 ΔE (CIE76)
    public double DeltaE(CIELabColor other)
    {
        var dl = L - other.L;
        var da = A - other.A;
        var db = B - other.B;
        return Math.Sqrt(dl * dl + da * da + db * db);
    }

    // 标准sRGB Color -> Lab (L=0..100, A,B约-128..127)
    public static CIELabColor FromDrawingColor(Color color)
    {
        byte r = color.R;
        byte g = color.G;
        byte b = color.B;

        // sRGB -> linear RGB
        double R = r / 255.0;
        double G = g / 255.0;
        double B = b / 255.0;

        R = (R > 0.04045) ? Math.Pow((R + 0.055) / 1.055, 2.4) : R / 12.92;
        G = (G > 0.04045) ? Math.Pow((G + 0.055) / 1.055, 2.4) : G / 12.92;
        B = (B > 0.04045) ? Math.Pow((B + 0.055) / 1.055, 2.4) : B / 12.92;

        // linear RGB -> XYZ (D65)
        double X = R * 0.4124 + G * 0.3576 + B * 0.1805;
        double Y = R * 0.2126 + G * 0.7152 + B * 0.0722;
        double Z = R * 0.0193 + G * 0.1192 + B * 0.9505;

        X /= 0.95047;
        Y /= 1.00000;
        Z /= 1.08883;

        Func<double, double> f = t => (t > 0.008856) ? Math.Pow(t, 1.0 / 3.0) : (7.787 * t + 16.0 / 116.0);

        double fx = f(X);
        double fy = f(Y);
        double fz = f(Z);

        double l = (116.0 * fy) - 16.0;
        double a = 500.0 * (fx - fy);
        double b_ = 200.0 * (fy - fz);

        return new CIELabColor(l, a, b_);
    }

    // Lab (L=0~100, a,b ~ -128~127) -> RGB Color
    public Color ToDrawingColor()
    {
        // Lab to XYZ
        double y = (L + 16.0) / 116.0;
        double x = A / 500.0 + y;
        double z = y - B / 200.0;

        x = PivotInverse(x) * 0.95047;
        y = PivotInverse(y) * 1.00000;
        z = PivotInverse(z) * 1.08883;

        // XYZ to linear RGB
        double r = x *  3.2406 + y * -1.5372 + z * -0.4986;
        double g = x * -0.9689 + y *  1.8758 + z *  0.0415;
        double b = x *  0.0557 + y * -0.2040 + z *  1.0570;

        r = GammaCorrect(r);
        g = GammaCorrect(g);
        b = GammaCorrect(b);

        return Color.FromArgb(
            Clamp((int)(r * 255)),
            Clamp((int)(g * 255)),
            Clamp((int)(b * 255))
        );
    }

    private static double PivotInverse(double n)
    {
        double delta = 6.0 / 29.0;
        return (n > delta) ? n * n * n : 3 * delta * delta * (n - 4.0 / 29.0);
    }

    private static double GammaCorrect(double channel)
    {
        if (channel <= 0.0031308)
            return 12.92 * channel;
        else
            return 1.055 * Math.Pow(channel, 1.0 / 2.4) - 0.055;
    }

    private static int Clamp(int val)
    {
        if (val < 0) return 0;
        if (val > 255) return 255;
        return val;
    }
}


class Program
{

    static readonly int bitmapSize = 16;
    static float factor = 1;
    static readonly string[] extensions = { ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff" };
    static int Main(string[] args) =>
        MainAsync(args).GetAwaiter().GetResult() ?? 0;

    static ConcurrentDictionary<Color, string> closestCache = new ConcurrentDictionary<Color, string>();

    static async Task<int?> MainAsync(string[] args)
    {
        if (args.Length == 0)
        {
            Console.WriteLine("拼贴画制作程序");
            Console.WriteLine("By UnknownMp & ChatGPT");
            Console.WriteLine("使用 Mono Runtime 与 System.Drawing 构建");
            Console.WriteLine("---------------------------------------");
            Console.WriteLine("用法: program genmask <图像目录路径>: 生成拼贴图像库");
            Console.WriteLine("      program applymask <模板路径> <图像路径> <FAC?>: 拼贴图像 (FAC: 缩放系数)");
            Console.WriteLine("      program applymasks <模板路径> <图像集路径> <FAC?>: 拼贴一组图像");
            Console.WriteLine("      program analayzeimages <模板路径>: 分析拼贴图像库, 生成 RGB 直方图 与 CIE LAB 散点图");
            Console.WriteLine("---------------------------------------");
            Console.WriteLine("gamask 与 applymasks 支持多核心并行");
            
            return 1;
        }

        string command = args[0];

        if (command == "genmask")
        {
            if (args.Length < 2)
            {
                Console.WriteLine("未提供图像路径!");
                return 2;
            }

            await GenMaskAsync(args[1]);
        }
        else if (command == "applymask")
        {
            if (args.Length < 3)
            {
                Console.WriteLine("未提供模板或图像路径!");
                return 3;
            }

            if (args.Length == 4)
            {
                factor = float.Parse(args[3]);
            }

            await ApplyMaskAsync(args[1], args[2]);
        }
        else if (command == "applymasks")
        {
            if (args.Length < 3)
            {
                Console.WriteLine("未提供模板或图像路径!");
                return 3;
            }

            if (args.Length == 4)
            {
                factor = float.Parse(args[3]);
            }

            await ApplyMasksAsync(args[1], args[2]);
        }
        else if (command == "analayzeimages")
        {
            if (args.Length < 2)
            {
                Console.WriteLine("未提供模板路径!");
                return 3;
            }

            await ImageSetColorAnalyzeAsync(args[1]);
        }
        else
        {
            Console.WriteLine($"未知命令: {command}");
            return 4;
        }

        return 0;
    }

    static async Task ImageSetColorAnalyzeAsync(string maskName)
    {
        string maskDir = Path.GetFileName(maskName) + ".processed";
        string json = await File.ReadAllTextAsync(Path.Combine(maskDir, "result.json"));
        var result = JsonConvert.DeserializeObject<ImageEntry[]>(json);

        int[,] histogramData = new int[3, 256];

        int maxR = 0;
        int maxG = 0;
        int maxB = 0;

        // 先统计频率并记录最大值
        foreach (var entry in result)
        {
            var color = entry.AverageColor;

            histogramData[0, color.R]++;
            histogramData[1, color.G]++;
            histogramData[2, color.B]++;

            if (histogramData[0, color.R] > maxR) maxR = histogramData[0, color.R];
            if (histogramData[1, color.G] > maxG) maxG = histogramData[1, color.G];
            if (histogramData[2, color.B] > maxB) maxB = histogramData[2, color.B];
        }

        var hH = 128;

        for (int i = 0; i < 256; i++)
        {
            histogramData[0, i] = maxR == 0 ? 0 : histogramData[0, i] * (hH - 1) / maxR;
            histogramData[1, i] = maxG == 0 ? 0 : histogramData[1, i] * (hH - 1) / maxG;
            histogramData[2, i] = maxB == 0 ? 0 : histogramData[2, i] * (hH - 1) / maxB;
        }

        using (var bmp = new Bitmap(256, hH))
        using (var gr = Graphics.FromImage(bmp))
        using (var bgBrush = new SolidBrush(Color.Black))
        {
            gr.FillRectangle(bgBrush, 0, 0, bmp.Width, bmp.Height);

            for (int i = 0; i < 256; i++)
            {
                int r = histogramData[0, i];
                int g = histogramData[1, i];
                int b = histogramData[2, i];

                int whiteH = Math.Min(Math.Min(r, g), b);
                int magentaH = Math.Min(r, b);
                int cyanH = Math.Min(g, b);
                int yellowH = Math.Min(r, g);

                int rH = r;
                int gH = g;
                int bH = b;

                // 可根据需要加入缩放比例 scale
                gr.FillRectangle(Brushes.Red, i, hH - 1 - rH, 1, rH);
                gr.FillRectangle(Brushes.Green, i, hH - 1 - gH, 1, gH);
                gr.FillRectangle(Brushes.Blue, i, hH - 1 - bH, 1, bH);
                gr.FillRectangle(Brushes.Yellow, i, hH - 1 - yellowH, 1, yellowH);
                gr.FillRectangle(Brushes.Cyan, i, hH - 1 - cyanH, 1, cyanH);
                gr.FillRectangle(Brushes.Magenta, i, hH - 1 - magentaH, 1, magentaH);
                gr.FillRectangle(Brushes.White, i, hH - 1 - whiteH, 1, whiteH);
            }
            bmp.Save("his.png");
        }

        // 创建画布，左右预留亮度条宽度，比如 50px
        int width = 512;
        int height = 512;
        int histWidth = 0;

        using (var bmp = new Bitmap(width + histWidth, height))
        using (var g = Graphics.FromImage(bmp))
        {
            g.Clear(Color.Black);

            // 统计L亮度直方图
            int[] lHistogram = new int[101]; // L通常在0-100范围

            foreach (var entry in result)
            {
                var lab = CIELabColor.FromDrawingColor(entry.AverageColor);

                int x = (int)((lab.A + 128) / 255.0 * (width - 1));
                int y = (int)((127 - lab.B) / 255.0 * (height - 1));

                if (x >= 0 && x < width && y >= 0 && y < height)
                {
                    bmp.SetPixel(x, y, entry.AverageColor);
                }

                int lIndex = (int)Math.Round(lab.L);
                if (lIndex >= 0 && lIndex <= 100)
                {
                    lHistogram[lIndex]++;
                }
            }

            bmp.Save("lab_scatter_hist.png");
        }
    }

    static async Task ApplyMaskAsync(string maskName, string imageDir)
    {
        string maskDir = Path.GetFileName(maskName) + ".processed";
        string outputDir = "processed-" + Path.GetFileName(imageDir);

        string json = await File.ReadAllTextAsync(Path.Combine(maskDir, "result.json"));
        var result = JsonConvert.DeserializeObject<ImageEntry[]>(json);

        var mapping = new ConcurrentDictionary<Color, string>();

        foreach (var item in result)
        {
            mapping[item.AverageColor] = Path.Combine(maskDir, item.FileName);
        }

        var sw = Stopwatch.StartNew();

        var src = new Bitmap(imageDir);

        var resized = ResizeImage(src, (int)(src.Width / bitmapSize * factor), (int)(src.Height / bitmapSize * factor));

        src.Dispose();

        GenerateMosaic(resized, outputDir, mapping, bitmapSize, bitmapSize);

        resized.Dispose();

        sw.Stop();

        Console.WriteLine($"Process image in {sw.ElapsedMilliseconds}ms");
    }

    static async Task ApplyMasksAsync(string maskName, string inputDir)
    {
        string maskDir = Path.GetFileName(maskName) + ".processed";

        string outputDir = Path.GetFileName(inputDir) + ".processed";

        Directory.CreateDirectory(outputDir);
        string json = await File.ReadAllTextAsync(Path.Combine(maskDir, "result.json"));
        var result = JsonConvert.DeserializeObject<ImageEntry[]>(json);

        var mapping = new ConcurrentDictionary<Color, string>();

        foreach (var item in result)
        {
            mapping[item.AverageColor] = Path.Combine(maskDir, item.FileName);
        }

        var swa = Stopwatch.StartNew();

        int count = 0;

        Console.WriteLine($"Using factor {factor}");

        var tasks = Directory
            .EnumerateFiles(inputDir)
            .Where(f => extensions.Contains(Path.GetExtension(f).ToLower()))
            .Select(inputPath => Task.Run(() =>
                {
                    count++;

                    Console.WriteLine($"Processing {Path.GetFileName(inputPath)}");

                    string outPath = Path.Combine(outputDir, Path.GetFileName(inputPath) + ".png");

                    var sw = Stopwatch.StartNew();

                    using (var src = new Bitmap(inputPath))
                    {
                        using (var resized = ResizeImage(src, (int)(src.Width / bitmapSize * factor), (int)(src.Height / bitmapSize * factor)))
                        {
                            GenerateMosaic(resized, outPath, mapping, bitmapSize, bitmapSize);
                        }
                    }

                    sw.Stop();

                    Console.WriteLine($"{Path.GetFileName(inputPath)} processed in {sw.ElapsedMilliseconds} ms");
                }
            ));

        await Task.WhenAll(tasks);

        swa.Stop();

        var totalTime = swa.ElapsedMilliseconds;

        Console.WriteLine($"Process {count} images in {totalTime}ms ({count * 1000 / (double)totalTime} img per sec ips)");
    }

    static void GenerateMosaic(Bitmap input, string outputPath, ConcurrentDictionary<Color, string> colorToImageMap, int tileWidth, int tileHeight)
    {
        int width = input.Width;
        int height = input.Height;

        string[,] matchedImages = new string[width, height];

        // 锁定位图像素数据
        BitmapData bmpData = input.LockBits(new Rectangle(0, 0, width, height),
            ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);

        int stride = bmpData.Stride;
        IntPtr scan0 = bmpData.Scan0;
        int bytesPerPixel = 4;

        byte[] pixels = new byte[stride * height];
        Marshal.Copy(scan0, pixels, 0, pixels.Length);

        input.UnlockBits(bmpData);

        Parallel.For(0, height, y =>
        {
            int rowOffset = y * stride;
            for (int x = 0; x < width; x++)
            {
                int index = rowOffset + x * bytesPerPixel;

                byte b = pixels[index];
                byte g = pixels[index + 1];
                byte r = pixels[index + 2];
                byte a = pixels[index + 3];

                if (a == 0)
                {
                    matchedImages[x, y] = null;
                    continue;
                }

                Color pixelColor = Color.FromArgb(a, r, g, b);

                string imagePath = FindWithCache(pixelColor, colorToImageMap);
                if (imagePath != null && System.IO.File.Exists(imagePath))
                    matchedImages[x, y] = imagePath;
                else
                    matchedImages[x, y] = null;
            }
        });

        // 单线程绘制结果图
        using (Bitmap result = new Bitmap(width * tileWidth, height * tileHeight))
        using (Graphics g = Graphics.FromImage(result))
        {
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++)
                {
                    string path = matchedImages[x, y];
                    if (string.IsNullOrEmpty(path)) continue;

                    using (Bitmap tile = new Bitmap(path))
                    {
                        g.DrawImage(tile, x * tileWidth, y * tileHeight, tileWidth, tileHeight);
                    }
                }

            result.Save(outputPath);
        }
    }

    static async Task GenMaskAsync(string inputDir)
    {
        string outputDir = Path.GetFileName(inputDir) + ".processed";

        Directory.CreateDirectory(outputDir);

        var swf = Stopwatch.StartNew();

        var tasks = Directory
            .EnumerateFiles(inputDir)
            .Where(f => extensions.Contains(Path.GetExtension(f).ToLower()))
            .Select(inputPath =>
            {
                return Task.Run(() =>
                {
                    try
                    {
                        string outPath = Path.Combine(outputDir, Path.GetFileName(inputPath) + ".png");

                        Console.WriteLine($"IN : {inputPath}");

                        var src = new Bitmap(inputPath);

                        Bitmap bmp = ResizeImage(src, bitmapSize, bitmapSize);

                        src.Dispose();

                        bmp.Save(outPath, ImageFormat.Png);

                        Rectangle rect = new Rectangle(0, 0, bmp.Width, bmp.Height);
                        BitmapData bmpData = bmp.LockBits(rect, ImageLockMode.ReadOnly, bmp.PixelFormat);

                        int bytesPerPixel = Image.GetPixelFormatSize(bmp.PixelFormat) / 8;
                        int height = bmp.Height;
                        int width = bmp.Width;
                        int stride = bmpData.Stride;

                        long sumR = 0, sumG = 0, sumB = 0;
                        long pixelCount = width * height;

                        try
                        {
                            IntPtr ptr = bmpData.Scan0;
                            int totalBytes = stride * height;
                            byte[] pixelValues = new byte[totalBytes];
                            Marshal.Copy(ptr, pixelValues, 0, totalBytes);

                            for (int y = 0; y < height; y++)
                            {
                                int rowStart = y * stride;
                                for (int x = 0; x < width; x++)
                                {
                                    int idx = rowStart + x * bytesPerPixel;
                                    byte b = pixelValues[idx];
                                    byte g = pixelValues[idx + 1];
                                    byte r = pixelValues[idx + 2];

                                    sumR += r;
                                    sumG += g;
                                    sumB += b;
                                }
                            }
                        }
                        finally
                        {
                            bmp.UnlockBits(bmpData);
                            bmp.Dispose();
                        }

                        byte avgR = (byte)(sumR / pixelCount);
                        byte avgG = (byte)(sumG / pixelCount);
                        byte avgB = (byte)(sumB / pixelCount);

                        Console.WriteLine($"OUT: {outPath}");

                        return new ImageEntry
                        {
                            FileName = $"{Path.GetFileName(inputPath)}.png",
                            AverageColor = Color.FromArgb(avgR, avgG, avgB)
                        };
                    }
                    catch (ArgumentException)
                    {
                        Console.WriteLine($"ERR: {inputPath}");
                        return null;
                    }
                });
            });

        swf.Stop();
        var swr = Stopwatch.StartNew();

        var results = await Task.WhenAll(tasks);

        swr.Stop();

        long totalTime = swf.ElapsedMilliseconds + swr.ElapsedMilliseconds;

        Console.WriteLine($"Process {results.Length} images in {totalTime}ms ({results.Length * 1000 / (double)totalTime} img per sec ips)");

        string json = JsonConvert.SerializeObject(results.Where(f => f != null));

        await File.WriteAllTextAsync(Path.Combine(outputDir, "result.json"), json);
    }


    static Bitmap ResizeImage(Image image, int width, int height)
    {
        var destRect = new Rectangle(0, 0, width, height);
        var destImage = new Bitmap(width, height);

        destImage.SetResolution(bitmapSize, bitmapSize);

        using (var graphics = Graphics.FromImage(destImage))
        {
            graphics.CompositingMode = System.Drawing.Drawing2D.CompositingMode.SourceCopy;
            graphics.CompositingQuality = System.Drawing.Drawing2D.CompositingQuality.HighQuality;
            graphics.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
            graphics.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.HighQuality;
            graphics.PixelOffsetMode = System.Drawing.Drawing2D.PixelOffsetMode.HighQuality;

            var wrapMode = new ImageAttributes();
            wrapMode.SetWrapMode(System.Drawing.Drawing2D.WrapMode.TileFlipXY);
            graphics.DrawImage(image, destRect, 0, 0, image.Width, image.Height, GraphicsUnit.Pixel, wrapMode);

            wrapMode.Dispose();
        }

        return destImage;
    }

    static string FindClosestColorName(Color target, ConcurrentDictionary<Color, string> colorDict)
    {
        Color? closestColor = null;
        int minDist = int.MaxValue;

        foreach (var entry in colorDict)
        {
            int dist = ColorDistanceSquared(target, entry.Key);
            if (dist < minDist)
            {
                minDist = dist;
                closestColor = entry.Key;
            }
        }

        return closestColor.HasValue ? colorDict[closestColor.Value] : null;
    }

    static int ColorDistanceSquared(Color a, Color b)
    {
        int dr = a.R - b.R;
        int dg = a.G - b.G;
        int db = a.B - b.B;
        return dr * dr + dg * dg + db * db;
    }

    static string FindWithCache(Color target, ConcurrentDictionary<Color, string> colorDict)
    {
        if (closestCache.TryGetValue(target, out var name))
            return name;

        name = FindClosestColorName(target, colorDict);
        closestCache[target] = name;
        return name;
    }
}
