export interface SiteLink {
  title: string
  url: string
  description?: string
  icon?: string
}

export interface SocialLink {
  title: string
  url: string
  icon?: string
}

export interface MusicTrack {
  title: string
  artist?: string
  url: string
}

export interface BackgroundSource {
  /**
   * 随机图 API 地址（优先加载）。
   * 留空字符串则跳过 API，直接使用本地图片。
   */
  api: string

  /**
   * API 加载超时时间（毫秒）。
   * 超过该时间图片仍未加载完成，则回退到本地图片。
   * 设置为 0 或负数表示不启用超时。
   */
  apiTimeout: number

  /**
   * 本地回退图片。
   * API 超时或加载失败时，会从对应数组中随机取一张。
   */
  local: {
    desktop: string[]
    mobile: string[]
  }
}

export interface CdnConfig {
  /** jsDelivr npm 镜像根地址，可替换为可用的加速镜像。 */
  jsdelivrNpmBase: string
}

export const siteConfig = {
  /* =================================
     CDN
     ================================= */

  cdn: {
    /* 更换为镜像时保留 /npm/ 路径，例如 https://镜像域名/npm/ */
    jsdelivrNpmBase:
      'https://jsd.yizex.cn/npm/',
  } satisfies CdnConfig,

  /* =================================
     Site
     ================================= */

  title:
    '花火の主页',

  /*
   * 头像：动图 WebP（无损，3 帧，与原始 GIF 像素一致）
   *
   * 母版 GIF 在 src/assets/icons/logo.gif，
   * 重新生成：
   *   python scripts/optimize-avatar.py
   */
  avatar:
    '/icon/logo.webp',

  /* =================================
     Background
     ================================= */

  background: {
    /* 随机图 API：优先加载，加载成功即作为背景 */
    api:
      'https://random.fwneko.com/api/random?type=auto',

    /*
     * API 超时时间（毫秒），超时后回退到本地图片。
     *
     * 随机图优先：只要 API 还能返回，就等它，
     * 不会因为本地图更快而先用本地图。
     *
     * 代价是这段时间用户会停在加载动画上，
     * 所以不要调得过大；想更快看到页面可以改小这个值
     * （例如 8000 = 最多等 8 秒就开始用本地图）。
     *
     * 等待期间会在 6 秒后以低优先级预下载本地回退图，
     * 真正超时切换时几乎无感。
     */
    apiTimeout:
      30000,

    /*
     * 本地回退图片：API 超时或加载失败时随机取一张。
     *
     * 统一使用 WebP：
     *   background1.webp
     *   background2.webp
     *
     * 直接往数组里继续添加即可，加载时会随机选取。
     *
     * 新增图片后，用以下命令重新生成 WebP 并压缩体积：
     *   python scripts/optimize-backgrounds.py
     */
    local: {
      desktop: [
        '/images/desktop/background1.webp',
        '/images/desktop/background2.webp',
        '/images/desktop/background3.webp',
        '/images/desktop/background4.webp',
        '/images/desktop/background5.webp',
        '/images/desktop/background6.webp',
      ],

      mobile: [
        '/images/mobile/background1.webp',
        '/images/mobile/background2.webp',
        '/images/mobile/background3.webp',
        '/images/mobile/background4.webp',
        '/images/mobile/background5.webp',
        '/images/mobile/background6.webp',
      ],
    },
  } satisfies BackgroundSource,

  /* =================================
     Weather
     ================================= */

  weather: {
    api:
      'https://weather.fwneko.com/api/weather',

    city:
      'Tokyo',

    countryCode:
      'JP',
  },

  /* =================================
     Music
     ================================= */

  music: {
    api:
      'https://api.qijieya.cn/meting/',

    server:
      'netease',

    type:
      'playlist',

    id:
      '9812150531',

    autoplay:
      false,

    tracks:
      [] as MusicTrack[],
  },

  /* =================================
     Hitokoto
     ================================= */

  hitokoto: {
    api:
      'https://v1.hitokoto.cn/?c=a&c=b&c=d&c=i&c=j&c=k',

    cacheKey:
      'homepage-hitokoto-cache',

    cacheLimit:
      10,
  },

  /* =================================
     Profile
     ================================= */

  profile: {
    title:
      '花火',
    name:
      'fwneko.com',

    subtitle:
      'Ciallo～(∠・ω< )⌒☆',

    /*
     * Weather API 
     */
    location:
      'China',
  },

  /* =================================
     Site Links
     ================================= */

  links: [
    {
      title:
        '摸鱼の客栈',
      url:
        'https://blog.fwneko.com',
      description:
        '记录没人看的技术和碎碎念',
      icon:
        '📖',
    },

    {
      title:
        '状态监控',

      url:
        'https://status.fwneko.com/',

      description:
        'Upkuma站点服务监测',

      icon:
        '🔬',
    },

    {
      title:
        '花火の图床',
      url:
        'https://img.255196.xyz/',
      description:
        '画廊展示',
      icon:
        '🎆',
    },

    {
      title:
        '网盘',
      url:
        'https://pan.fwneko.com',
      description:
        '自建Openlist网盘',
      icon:
        '💿',
    },

    {
      title:
        '媒体',
      url:
        'https://tv.fwneko.com',
      description:
        'JellyFin媒体库',
      icon:
        '📺',
    },
    {
      title:
        '花火火の随机图片API',
      url:
        'https://random.fwneko.com',
      description:
        '一个轻量、简单、易维护的二次元随机图片 API',
      icon:
        '🖼️',
    },
  ] satisfies SiteLink[],

  /* =================================
     Social Links
     ================================= */

  socials: [
    {
      title:
        'GitHub',
      url:
        'https://github.com/Hanabiiiiii',
      icon:
        '/icon/github.svg',
    },
    {
      title:
        'Email',
      url:
        'mailto:hanabimiao@qq.com',
      icon:
        '/icon/email.svg',
    },
    {
      title:
        'Bilibili',
      url:
        'https://space.bilibili.com/355164841/bangumi',
      icon:
        '/icon/bilibili.svg',
    },
    {
      title:
        'QQ',
      url:
        'tencent://Message/?Uin=2131369826&websiteName=qzone.qq.com&Menu=yes',
      icon:
        '/icon/qq.svg',
    },
    {
      title:
        'Telegram',
      url:
        'https://t.me/baka255',
      icon:
        '/icon/telegram.svg',
    },
    {
      title:
        'X',
      url:
        'https://x.com/hanabinyaa',
      icon:
        '/icon/x.svg',
    },
  ] satisfies SocialLink[],
}
