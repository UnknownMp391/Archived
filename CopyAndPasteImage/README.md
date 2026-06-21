# 拼贴画生成器

一个非常好用的拼贴画生成工具 (如说)

C# 编写, 使用 Mono Runtime (为什么不用 .NET Core, 闲的)

图像处理使用 System.Drawing *(坑是真的多)*

**支持多核心并行!**

```
default@default:~/Projects/CopyAndPasteImage$ ./App
拼贴画制作程序
By UnknownMp & ChatGPT
使用 Mono Runtime 与 System.Drawing 构建
---------------------------------------
用法: program genmask <图像目录路径>: 生成拼贴图像库
      program applymask <模板路径> <图像路径> <FAC?>: 拼贴图像S* (FAC: 缩放系数)
      program applymasks <模板路径> <图像集路径> <FAC?>: 拼贴一组图像
      program analayzeimages <模板路径>: 分析拼贴图像库, 生成 RGB 直方图 与 CIE LAB 散点图
---------------------------------------
gamask 与 applymasks 支持多核心并行
```

~~下次再用 Mono Runtime 我就是 S*~~