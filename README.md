# Homepage

一个基于 Vue 3 + Vite + TypeScript 开发的个人主页。

整体设计以简洁、轻量和玻璃拟态（Liquid Glass）为核心，加入了深色 / 浅色主题切换、动态背景、音乐播放器、歌词显示、天气信息、一言等功能。

> Personal Homepage · Vue 3 · Vite · TypeScript · Liquid Glass

---

## ✨ Features

### 🎨 主题切换

支持深色与浅色主题：

- 🌙 深色主题
- ☀️ 浅色主题
- 记忆用户上次选择的主题
- 平滑的主题颜色过渡
- 根据主题自动调整文字、阴影与玻璃效果

默认使用深色主题。

---

### 🖼️ 动态背景

主页使用动态背景图片，并通过透明渐变覆盖层适配不同主题。

特点：

- 不直接对原始背景图片进行模糊处理
- 深色 / 浅色主题使用不同的透明覆盖层
- 保持背景图片原始清晰度
- 支持横向 / 纵向图片
- 页面整体保持柔和的视觉效果

---

### 🫧 Liquid Glass

页面大量使用玻璃拟态设计。

主要特点：

- 半透明背景
- `backdrop-filter`
- 柔和高光
- 半透明边框
- 轻量阴影
- 圆角卡片
- 深色 / 浅色主题分别适配

整体效果尽量保持轻薄，不使用过重的黑色内阴影。

---

### 👤 Profile Card

个人信息卡片包含：

- 头像
- 昵称
- 个人简介
- 地理位置
- 当前时间
- 玻璃拟态卡片

文字颜色会随着主题平滑过渡。

---

### 🔗 Website Links

支持展示常用网站与项目链接。

每个链接包含：

- 网站名称
- 网站描述
- 跳转箭头
- Hover 动画

标题和描述会根据当前主题自动调整颜色和阴影。

---

### 🎵 Music Player

内置音乐播放器。

目前支持：

- 播放 / 暂停
- 上一首 / 下一首
- 播放进度调整
- 音量调整
- 静音切换
- 音乐列表
- 当前播放歌曲显示
- 歌词显示
- 歌词自动跟随播放进度
- 歌曲切换时自动加载歌词

播放器采用独立组件设计，音乐逻辑与 UI 样式分离。

---

### 💬 Lyrics

音乐播放器支持 LRC 歌词。

包括：

- LRC 时间轴解析
- 当前歌词自动切换
- 歌词加载状态
- 歌词加载失败提示
- 无歌词提示
- 歌词切换动画

歌词字号与「一言」等页面文字保持接近。

---

### 🌤️ Weather

支持天气信息展示。

天气数据通过独立 API 获取，前端只负责展示。

由于浏览器存在 CORS 限制，天气 API 推荐通过自己的 Worker / 反向代理进行转发。

---

### 💭 Hitokoto

支持一言（Hitokoto）展示。

包含：

- 一言内容
- 来源信息
- 请求状态
- 加载失败处理
- 深色 / 浅色主题自动适配

---

## ⚡ 性能优化

### jsDelivr 镜像

首页 LXGW WenKai 字体使用 jsDelivr npm 包，可在
`src/config/site.ts` 的 `siteConfig.cdn.jsdelivrNpmBase` 中修改镜像根地址。
地址需要包含 `/npm/`，例如 `https://镜像域名/npm/`；预连接与字体 CSS
都会使用该配置。

### 背景图：WebP + 尺寸收敛

`public/images` 下的背景图统一使用 WebP，
并限制最大宽度（桌面 1920px / 移动 1440px）：

```bash
python scripts/optimize-backgrounds.py
```

脚本会按"体积上限"逐档调整质量（不低于 q68），
转换完成后删除原始 JPG（母版在 git 历史里）。

### 字体：WOFF + 异步字体 CSS

- Pacifico 用 WOFF 1.0（zlib 逐表压缩）提供，
  字形 / 度量 / hinting 与 TTF 完全一致，体积约为 44%。

  ```bash
  python scripts/convert-font.py \
    src/assets/fonts/Pacifico-Regular-all.ttf \
    public/font/Pacifico-Regular.woff
  ```

  脚本解码校验不通过时不会写出文件；母版 TTF 放在
  `src/assets/fonts/`，不参与打包。

- LXGW WenKai 的字体 CSS 仍然用 `preload` 抢最高优先级，
  但改成 `media="print"` + `onload` 切换的非阻塞写法：
  CDN 不可达时页面不再白屏等待连接超时。
  字体本身由 LoadingScreen 统一等待，正常网络下依旧是
  "字体就绪 → 揭幕"，不会看到 fallback 字体跳动。

### 加载流程

- 背景图 **随机图优先**：API 超时上限 30 秒
  （`siteConfig.background.apiTimeout`）。
  只要 API 还能返回就一直等它，不会因为本地图更快就先用本地图；
  想更快看到页面可以把这个值改小（例如 8000）。
- 等待 API 期间（6 秒后）以 `fetchpriority="low"`
  预下载同一张本地回退图，超时切换时几乎无感，
  且不会与 API 图抢带宽。
- Loading 对次要请求（歌单、一言等）最多再等 6 秒，
  避免单个慢接口把首页按在加载动画上。
- Loading 结束后立即还原被拦截的 `window.fetch`。
- Vue / Pinia 单独分包（`vendor-vue`），发版后业务代码变化时
  vendor 缓存依然可用。

### 头像：动图 WebP

头像原本是 197KB 的 3 帧 GIF，
无损转成动图 WebP 后 48KB，像素与帧时长完全一致：

```bash
python scripts/optimize-avatar.py
```

母版 GIF 放在 `src/assets/icons/`（不参与打包），
`siteConfig.avatar` 指向生成出来的 `/icon/logo.webp`。

---

## 🛠️ Tech Stack

| Technology | Description |
| --- | --- |
| Vue 3 | Frontend Framework |
| TypeScript | Programming Language |
| Vite | Build Tool |
| Pinia | State Management |
| SCSS | Styling |
| HTML5 | Page Structure |
| CSS3 | Visual Effects |
| Fetch API | Network Requests |

---

## 📁 Project Structure

```text
Homepage
├── public/
│
├── src/
│   ├── assets/
│   │   └── styles/
│   │       ├── animations.scss
│   │       ├── global.scss
│   │       └── variables.scss
│   │
│   ├── components/
│   │   ├── Background/
│   │   │   └── BackgroundLayer.vue
│   │   │
│   │   ├── Loading/
│   │   │   └── LoadingScreen.vue
│   │   │
│   │   ├── Music/
│   │   │   └── MusicPlayer.vue
│   │   │
│   │   ├── Profile/
│   │   │   └── ProfileCard.vue
│   │   │
│   │   ├── ThemeToggle/
│   │   │   └── ThemeToggle.vue
│   │   │
│   │   ├── Styles/
│   │   │   └── Music/
│   │   │       └── music.scss
│   │   │
│   │   └── Use/
│   │       └── Music/
│   │           └── Music.ts
│   │
│   ├── config/
│   │   └── site.ts
│   │
│   ├── views/
│   │   └── Home.vue
│   │
│   ├── App.vue
│   └── main.ts
│
├── index.html
├── package.json
├── pnpm-lock.yaml
├── tsconfig.json
├── vite.config.ts
└── README.md
