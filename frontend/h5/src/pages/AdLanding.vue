<template>
  <div class="ad-page">
    <!-- 动态背景光晕 -->
    <div class="bg-glow glow-1"></div>
    <div class="bg-glow glow-2"></div>
    <div class="bg-glow glow-3"></div>

    <!-- 顶部导航 -->
    <header class="ad-nav fade-in-down">
      <div class="ad-brand">
        <div class="ad-brand__logo">
          <img
            v-if="settings.system_logo_url"
            :src="getResourceUrl(settings.system_logo_url)"
            :alt="settings.system_name"
          />
          <svg v-else class="default-logo" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" stroke-width="2"/>
            <path d="M7 12L10.5 15.5L18 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="ad-brand__copy">
          <strong>{{ settings.system_name }}</strong>
          <small class="tech-text">
            <span class="status-dot"></span> 
            {{ settings.system_subtitle || '区块链可信溯源网络' }}
          </small>
        </div>
      </div>

      <div class="ad-nav__actions">
        <button class="btn btn-ghost" @click="goTrace">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg>
          溯源查询
        </button>
        <button class="btn btn-primary" @click="scrollToContact">商业合作</button>
      </div>
    </header>

    <!-- 主视觉区域 -->
    <section class="hero-shell">
      <div class="hero-copy slide-up">
        <div class="hero-badge">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
          星火链网 · 可信展示官网
        </div>
        <h1 class="gradient-text">让每一份好农品<br />都有据可查</h1>
        <p>
          基于区块链底层技术，打造从“田间到舌尖”的全链路数字化名片。不仅展示自然生长的馈赠，更呈现无可篡改的品质保障。
        </p>

        <div class="hero-points">
          <span>品牌官网展示</span>
          <span>真实溯源链路</span>
          <span>合作入口直达</span>
        </div>

        <div class="hero-actions">
          <button class="btn btn-primary btn-large" @click="goTrace">查看链上档案</button>
          <button class="btn btn-secondary btn-large" @click="scrollToShowcase">探索产品</button>
        </div>

        <div class="hero-stats">
          <div class="hero-stat-card">
            <strong>分布式信任</strong>
            <span>去中心化溯源体系</span>
          </div>
          <div class="hero-stat-card">
            <strong>{{ settings.company_name || '请在后台补充合作主体' }}</strong>
            <span>{{ settings.company_name ? '平台认证主体' : '系统配置未完善时这里会提示补充' }}</span>
          </div>
          <div class="hero-stat-card">
            <strong>全链路监控</strong>
            <span>实时数据上链</span>
          </div>
        </div>
      </div>

      <div class="hero-visual">
        <div class="hero-visual__panel hero-visual__panel--main float-anim">
          <div class="img-overlay"></div>
          <img :src="heroImages[0]" alt="生态农业展示" />
          <div class="floating-badge badge-1">
            <span class="pulse"></span> 产地直采认证
          </div>
        </div>
        <div class="hero-visual__side float-anim-delayed">
          <div class="hero-visual__panel hero-visual__panel--side">
            <div class="img-overlay"></div>
            <img :src="heroImages[1]" alt="数字化监控" />
          </div>
          <div class="hero-visual__meta glass-card">
            <div class="meta-icon">
              <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
            </div>
            <strong>数字农业生态</strong>
            <span>赋能品牌与渠道商业增长</span>
          </div>
        </div>
      </div>
    </section>

    <section class="trust-strip">
      <div class="trust-strip__item">
        <strong>视觉展示</strong>
        <span>品牌官网风格，不像业务后台页面。</span>
      </div>
      <div class="trust-strip__item">
        <strong>真实配置</strong>
        <span>自动读取系统名称、Logo、电话和邮箱。</span>
      </div>
      <div class="trust-strip__item">
        <strong>合作转化</strong>
        <span>招商按钮与联络信息前置，方便直接沟通。</span>
      </div>
      <div class="trust-strip__item">
        <strong>后续扩展</strong>
        <span>还能继续接案例、留资表单和动态栏目。</span>
      </div>
    </section>

    <!-- 核心价值 -->
    <section class="value-strip slide-up-delayed">
      <div class="value-card hover-lift">
        <div class="value-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M7 20c6 0 10-4 10-10V4h-6C5 4 3 8 3 12s1.5 8 4 8Z"></path>
            <path d="M8 14c1.5-1 3.5-2 6-3"></path>
          </svg>
        </div>
        <strong>源头品牌展示</strong>
        <span>融合产品视觉与品牌基因，构建极具自然美学的高级对外官网。</span>
      </div>
      <div class="value-card hover-lift">
        <div class="value-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M10 13a5 5 0 0 1 0-7l1.2-1.2a5 5 0 0 1 7 7L17 13"></path>
            <path d="M14 11a5 5 0 0 1 0 7l-1.2 1.2a5 5 0 0 1-7-7L7 11"></path>
          </svg>
        </div>
        <strong>可信数据上链</strong>
        <span>不仅是静态展示，深度打通底层业务，每一条流转记录皆真实可查。</span>
      </div>
      <div class="value-card hover-lift">
        <div class="value-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M8 12l2 2 3-3"></path>
            <path d="M3 10l4-4 4 4-4 4-4-4Z"></path>
            <path d="M13 10l4-4 4 4-4 4-4-4Z"></path>
          </svg>
        </div>
        <strong>高效商业转化</strong>
        <span>前置渠道与招商触点，缩短合作沟通链路，驱动业务高速增长。</span>
      </div>
    </section>

    <!-- 产品展示 -->
    <section id="showcase" class="section-shell">
      <div class="section-head slide-up">
        <div class="section-head__left">
          <span class="section-head__eyebrow">Product Showcase</span>
          <h2>多维重构您的产品名片</h2>
        </div>
        <p>告别千篇一律的图文堆砌，用高级卡片式排版与微交互，重塑产品生命力的数字表达。</p>
      </div>

      <div class="showcase-grid">
        <article
          v-for="(item, index) in showcaseItems"
          :key="item.title"
          class="showcase-card hover-scale"
          :class="`showcase-card--${index + 1}`"
          :style="{ animationDelay: `${index * 0.15}s` }"
        >
          <div class="showcase-card__image">
            <div class="img-zoom-wrapper">
              <img :src="item.image" :alt="item.title" loading="lazy" />
            </div>
            <div class="showcase-card__badge">{{ item.badge }}</div>
          </div>
          <div class="showcase-card__copy">
            <strong>{{ item.title }}</strong>
            <p>{{ item.desc }}</p>
          </div>
        </article>
      </div>
    </section>

    <!-- 平台能力 -->
    <section class="section-shell feature-shell">
      <div class="feature-content slide-up">
        <div class="feature-text">
          <span class="section-head__eyebrow">Technology Edge</span>
          <h2>科技底座，业务引擎</h2>
          <p>
            这不仅仅是一个漂亮的展示页，它是连接消费者、渠道商和溯源后台的枢纽中枢。配置自动同步，功能无限扩展。
          </p>
        </div>
        <div class="feature-grid">
          <div class="feature-item">
            <div class="feat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M12 15.5A3.5 3.5 0 1 0 12 8.5a3.5 3.5 0 0 0 0 7Z"></path>
                <path d="M19.4 15a1 1 0 0 0 .2 1.1l.1.1a1 1 0 0 1 0 1.4l-1.2 1.2a1 1 0 0 1-1.4 0l-.1-.1a1 1 0 0 0-1.1-.2 1 1 0 0 0-.6.9V20a1 1 0 0 1-1 1h-1.7a1 1 0 0 1-1-1v-.2a1 1 0 0 0-.6-.9 1 1 0 0 0-1.1.2l-.1.1a1 1 0 0 1-1.4 0l-1.2-1.2a1 1 0 0 1 0-1.4l.1-.1a1 1 0 0 0 .2-1.1 1 1 0 0 0-.9-.6H4a1 1 0 0 1-1-1v-1.7a1 1 0 0 1 1-1h.2a1 1 0 0 0 .9-.6 1 1 0 0 0-.2-1.1l-.1-.1a1 1 0 0 1 0-1.4l1.2-1.2a1 1 0 0 1 1.4 0l.1.1a1 1 0 0 0 1.1.2 1 1 0 0 0 .6-.9V4a1 1 0 0 1 1-1h1.7a1 1 0 0 1 1 1v.2a1 1 0 0 0 .6.9 1 1 0 0 0 1.1-.2l.1-.1a1 1 0 0 1 1.4 0l1.2 1.2a1 1 0 0 1 0 1.4l-.1.1a1 1 0 0 0-.2 1.1 1 1 0 0 0 .9.6H20a1 1 0 0 1 1 1v1.7a1 1 0 0 1-1 1h-.2a1 1 0 0 0-.9.6Z"></path>
              </svg>
            </div>
            <div>
              <strong>配置中台化</strong>
              <p>系统名称、Logo、公司信息从云端实时同步，告别繁琐的手动维护。</p>
            </div>
          </div>
          <div class="feature-item">
            <div class="feat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M12 3a9 9 0 1 0 0 18h1.2a2.8 2.8 0 1 0 0-5.6H12a1.8 1.8 0 1 1 0-3.6h4A5 5 0 0 0 16 3h-4Z"></path>
                <path d="M7.5 10.5h.01M9.5 7.5h.01M14.5 7.5h.01"></path>
              </svg>
            </div>
            <div>
              <strong>极致美学体验</strong>
              <p>自然绿意碰撞数据科技，留白艺术与呼吸感动效，呈现旗舰级质感。</p>
            </div>
          </div>
          <div class="feature-item">
            <div class="feat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <circle cx="12" cy="12" r="8"></circle>
                <circle cx="12" cy="12" r="4"></circle>
                <path d="M12 8v4l2.5 2.5"></path>
              </svg>
            </div>
            <div>
              <strong>商业触达前置</strong>
              <p>精妙的 CTA (Call To Action) 布局，让每一次访问都有机会转化为合作。</p>
            </div>
          </div>
          <div class="feature-item">
            <div class="feat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M5 19c2.5-.5 4.5-2 6-4.5l-1.5-1.5C7 14.5 5.5 16.5 5 19Z"></path>
                <path d="M14 10 9 15"></path>
                <path d="M13 4c3.5 0 7 3.5 7 7-2 .4-4.2 1.7-6.3 3.7L9.3 10.3C11.3 8.2 12.6 6 13 4Z"></path>
              </svg>
            </div>
            <div>
              <strong>无限模块扩展</strong>
              <p>采用组件化架构，随时无缝接入留资表单、招商政策、动态新闻等业务模块。</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section-shell process-shell">
      <div class="section-head slide-up">
        <div class="section-head__left">
          <span class="section-head__eyebrow">Cooperation Flow</span>
          <h2>合作展示也可以很清楚</h2>
        </div>
        <p>把合作路径说得直白一点，让品牌方、渠道方、采购方一眼知道怎么往下走。</p>
      </div>

      <div class="process-grid">
        <div class="process-card">
          <span class="process-card__index">01</span>
          <strong>了解品牌与产品</strong>
          <p>先通过展示页快速了解产品风格、品牌定位和溯源能力。</p>
        </div>
        <div class="process-card">
          <span class="process-card__index">02</span>
          <strong>进入合作沟通</strong>
          <p>通过电话或邮箱直接对接，不需要再四处找联系人。</p>
        </div>
        <div class="process-card">
          <span class="process-card__index">03</span>
          <strong>按业务继续扩展</strong>
          <p>后续可以继续接招商政策、案例介绍、商品列表和留资表单。</p>
        </div>
      </div>
    </section>

    <!-- 联系合作 -->
    <section id="contact" class="section-shell contact-shell slide-up">
      <div class="contact-card glass-panel">
        <div class="contact-copy">
          <span class="section-head__eyebrow">Cooperation</span>
          <h2>共建农业生态新未来</h2>
          <p>
            如果你正在寻找一套既能展示产品极佳品质，又能传递溯源信任感的解决方案，请即刻与我们取得联系。
          </p>

          <div class="contact-list">
            <div class="contact-item hover-lift">
              <div class="contact-item__icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M4 21h16"></path>
                  <path d="M7 21V7l5-3 5 3v14"></path>
                  <path d="M9 10h.01M9 13h.01M9 16h.01M15 10h.01M15 13h.01M15 16h.01"></path>
                </svg>
              </div>
              <div class="contact-item__info">
                <span>认证机构 / 主体</span>
                <strong>{{ settings.company_name || '请在后台系统配置里填写公司名称' }}</strong>
              </div>
            </div>
            <div class="contact-item hover-lift">
              <div class="contact-item__icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M22 16.9v3a2 2 0 0 1-2.2 2A19.8 19.8 0 0 1 11.2 19a19.4 19.4 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7l.5 3a2 2 0 0 1-.6 1.8l-1.3 1.3a16 16 0 0 0 6.5 6.5l1.3-1.3a2 2 0 0 1 1.8-.6l3 .5A2 2 0 0 1 22 16.9Z"></path>
                </svg>
              </div>
              <div class="contact-item__info">
                <span>专属商务热线</span>
                <strong>{{ settings.contact_phone || '请在后台系统配置里填写联系电话' }}</strong>
              </div>
            </div>
            <div class="contact-item hover-lift">
              <div class="contact-item__icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M4 6h16v12H4z"></path>
                  <path d="m4 8 8 6 8-6"></path>
                </svg>
              </div>
              <div class="contact-item__info">
                <span>合作邮箱</span>
                <strong>{{ settings.contact_email || '请在后台系统配置里完善邮箱' }}</strong>
              </div>
            </div>
          </div>

          <div class="contact-actions">
            <a v-if="settings.contact_phone" class="btn btn-primary btn-large pulse-btn" :href="`tel:${settings.contact_phone}`">
              立即致电沟通
            </a>
            <a v-if="settings.contact_email" class="btn btn-secondary btn-large" :href="`mailto:${settings.contact_email}`">
              发送合作意向
            </a>
          </div>
        </div>

        <div class="contact-side">
          <div class="contact-side__bg"></div>
          <div class="contact-side__content">
            <div class="contact-side__logo">
              <img v-if="settings.system_logo_url" :src="getResourceUrl(settings.system_logo_url)" alt="Logo" />
              <svg v-else viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" stroke-width="2"/><path d="M7 12L10.5 15.5L18 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </div>
            <strong>{{ settings.system_name }}</strong>
            <p>{{ settings.system_subtitle || '数字农业溯源标准制定者' }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="ad-footer">
      <div class="footer-content">
        <span>© {{ currentYear }} {{ settings.system_name }}. 保留所有权利.</span>
        <span class="footer-tech">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1"></path></svg>
          基于可信区块链技术构建
        </span>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import adImage1 from '@/assets/ad/1.png'
import adImage2 from '@/assets/ad/2.png'
import adImage3 from '@/assets/ad/3.png'
import adImage4 from '@/assets/ad/4.png'

const rawApiBaseUrl = import.meta.env?.VITE_API_BASE_URL || ''
const defaultBaseUrl = typeof window !== 'undefined' ? window.location.origin : ''
const API_BASE_URL = rawApiBaseUrl === '' ? defaultBaseUrl : rawApiBaseUrl

const settings = ref({
  system_name: '农科溯源中枢系统',
  system_subtitle: '全链路可信资产网络',
  system_logo_url: '',
  company_name: '',
  contact_phone: '',
  contact_email: '',
})

const currentYear = new Date().getFullYear()

const heroImages = [adImage1, adImage2]

const showcaseItems = [
  {
    image: adImage1,
    badge: '源头产地',
    title: '生态种植基地',
    desc: '航拍级基地全景，展现最真实的自然生长环境与得天独厚的地理优势。',
  },
  {
    image: adImage2,
    badge: '数据上链',
    title: '生长周期监控',
    desc: '物联网设备实时采集温湿度、土壤数据，自动上链不可篡改。',
  },
  {
    image: adImage3,
    badge: '品质把控',
    title: '标准化加工仓储',
    desc: '透明化展示分拣、包装、质检流程，让渠道商与消费者吃下定心丸。',
  },
  {
    image: adImage4,
    badge: '商业合作',
    title: '渠道赋能展示',
    desc: '整合溯源体系与品牌背书，为经销商提供强有力的数字化营销工具。',
  },
]

function getResourceUrl(path: string) {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:image')) {
    return path
  }
  return `${API_BASE_URL.replace(/\/+$/, '')}/${path.replace(/^\/+/, '')}`
}

async function loadSettings() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/admin/system-settings/public`)
    if (!response.ok) {
      throw new Error('load settings failed')
    }
    const data = await response.json()
    if(data) {
      settings.value = { ...settings.value, ...data }
    }
    document.title = `${settings.value.system_name} - 品牌展示`
  } catch (_error) {
    document.title = '农产品溯源系统 - 品牌展示'
  }
}

function scrollToContact() {
  document.getElementById('contact')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function scrollToShowcase() {
  document.getElementById('showcase')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function goTrace() {
  window.location.href = '/trace'
}

onMounted(() => {
  loadSettings()
})
</script>

<style scoped>
/* ================= 全局 & 变量 ================= */
.ad-page {
  --primary: #10b981;
  --primary-dark: #059669;
  --secondary: #0ea5e9;
  --text-main: #0f172a;
  --text-muted: #64748b;
  --surface: rgba(255, 255, 255, 0.85);
  --border-color: rgba(203, 213, 225, 0.4);
  
  min-height: 100vh;
  padding: 24px 5%;
  background-color: #f8fafc;
  color: var(--text-main);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  position: relative;
  overflow: hidden;
  z-index: 1;
}

/* 动态背景光晕 (增加科技感) */
.bg-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  z-index: -1;
  opacity: 0.5;
  animation: pulse-glow 10s infinite alternate;
}
.glow-1 { top: -10%; left: -5%; width: 500px; height: 500px; background: rgba(16, 185, 129, 0.15); }
.glow-2 { bottom: -20%; right: -10%; width: 600px; height: 600px; background: rgba(14, 165, 233, 0.1); }
.glow-3 { top: 40%; left: 40%; width: 400px; height: 400px; background: rgba(52, 211, 153, 0.08); }

/* 通用容器宽度 */
.ad-nav, .hero-shell, .value-strip, .section-shell, .ad-footer {
  width: min(1280px, 100%);
  margin: 0 auto;
}

/* ================= 按钮 & 交互组件 ================= */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: none;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  white-space: nowrap;
}
.btn-primary {
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  color: white;
  padding: 10px 24px;
  border-radius: 999px;
  box-shadow: 0 8px 20px rgba(16, 185, 129, 0.25);
}
.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 24px rgba(16, 185, 129, 0.35);
}
.btn-secondary {
  background: white;
  color: var(--text-main);
  padding: 10px 24px;
  border-radius: 999px;
  border: 1px solid var(--border-color);
  box-shadow: 0 4px 12px rgba(0,0,0,0.03);
}
.btn-secondary:hover {
  border-color: var(--primary);
  color: var(--primary);
  transform: translateY(-2px);
}
.btn-ghost {
  background: transparent;
  color: var(--text-muted);
  padding: 10px 16px;
  border-radius: 999px;
}
.btn-ghost:hover {
  background: rgba(0,0,0,0.04);
  color: var(--primary);
}
.btn-large {
  padding: 14px 32px;
  font-size: 16px;
}

/* ================= 导航栏 ================= */
.ad-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-radius: 24px;
  border: 1px solid var(--border-color);
  box-shadow: 0 10px 30px rgba(0,0,0,0.02);
  margin-top: 10px;
  margin-bottom: 40px;
}
.ad-brand { display: flex; align-items: center; gap: 16px; }
.ad-brand__logo {
  width: 48px; height: 48px;
  border-radius: 14px;
  background: linear-gradient(135deg, #e0f2fe 0%, #d1fae5 100%);
  display: flex; align-items: center; justify-content: center;
  color: var(--primary-dark);
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.5);
}
.ad-brand__logo img { width: 100%; height: 100%; object-fit: cover; border-radius: 14px; }
.ad-brand__logo svg { width: 28px; height: 28px; }
.ad-brand__copy strong { font-size: 18px; letter-spacing: 0.5px; }
.tech-text {
  display: flex; align-items: center; gap: 6px;
  font-size: 12px; color: var(--text-muted); margin-top: 4px;
}
.status-dot {
  width: 6px; height: 6px; border-radius: 50%;
  background-color: var(--primary);
  box-shadow: 0 0 8px var(--primary);
  animation: pulse-dot 2s infinite;
}
.ad-nav__actions { display: flex; gap: 12px; }

/* ================= Hero 区域 ================= */
.hero-shell {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  padding: 40px 0 80px;
}
.hero-badge {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 8px 16px; border-radius: 999px;
  background: rgba(16, 185, 129, 0.1);
  color: var(--primary-dark);
  font-size: 13px; font-weight: 600;
  border: 1px solid rgba(16, 185, 129, 0.2);
  margin-bottom: 24px;
}
.gradient-text {
  font-size: clamp(40px, 5vw, 64px);
  line-height: 1.1;
  font-weight: 800;
  letter-spacing: -1px;
  background: linear-gradient(135deg, #020617 0%, #1e293b 50%, var(--primary-dark) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 24px;
}
.hero-copy p {
  font-size: 18px; line-height: 1.7; color: var(--text-muted);
  max-width: 90%; margin-bottom: 40px;
}
.hero-points {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: -8px 0 30px;
}
.hero-points span {
  padding: 10px 14px;
  border-radius: 999px;
  background: rgba(255,255,255,0.68);
  border: 1px solid rgba(16, 185, 129, 0.14);
  color: #296544;
  font-size: 13px;
  box-shadow: 0 8px 20px rgba(0,0,0,0.02);
}
.hero-actions { display: flex; gap: 16px; margin-bottom: 48px; }
.hero-stats {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;
  padding-top: 32px; border-top: 1px solid var(--border-color);
}
.hero-stat-card strong { display: block; font-size: 16px; color: var(--text-main); margin-bottom: 4px;}
.hero-stat-card span { font-size: 13px; color: var(--text-muted); }

/* Hero 右侧图片群 */
.hero-visual {
  display: grid; grid-template-columns: 1fr 240px; gap: 24px;
  align-items: center; position: relative;
}
.hero-visual__panel {
  border-radius: 32px; overflow: hidden; position: relative;
  box-shadow: 0 24px 50px rgba(0,0,0,0.08);
}
.hero-visual__panel img { width: 100%; height: 100%; object-fit: cover; display: block; }
.img-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(to bottom, transparent 60%, rgba(0,0,0,0.4) 100%);
  z-index: 1; pointer-events: none;
}
.hero-visual__panel--main { height: 560px; }
.hero-visual__side { display: grid; gap: 24px; }
.hero-visual__panel--side { height: 280px; border-radius: 28px; }
.floating-badge {
  position: absolute; bottom: 30px; left: 30px; z-index: 2;
  background: rgba(255,255,255,0.9); backdrop-filter: blur(8px);
  padding: 12px 20px; border-radius: 16px; font-weight: 600;
  display: flex; align-items: center; gap: 10px;
  box-shadow: 0 10px 25px rgba(0,0,0,0.1);
}
.floating-badge .pulse {
  width: 10px; height: 10px; background: var(--primary); border-radius: 50%;
  box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
  animation: pulse-ring 1.5s infinite cubic-bezier(0.66, 0, 0, 1);
}
.hero-visual__meta {
  padding: 24px; border-radius: 28px;
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  color: white; position: relative; overflow: hidden;
}
.hero-visual__meta::before {
  content: ''; position: absolute; top: 0; right: 0; bottom: 0; left: 0;
  background: url('data:image/svg+xml;utf8,<svg width="20" height="20" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg"><circle cx="2" cy="2" r="1" fill="rgba(255,255,255,0.1)"/></svg>') repeat;
}
.meta-icon {
  width: 40px; height: 40px; background: rgba(255,255,255,0.2);
  border-radius: 12px; display: flex; align-items: center; justify-content: center;
  margin-bottom: 16px;
}
.hero-visual__meta strong { display: block; font-size: 18px; margin-bottom: 4px; position: relative; z-index: 1;}
.hero-visual__meta span { font-size: 13px; opacity: 0.9; position: relative; z-index: 1;}

/* ================= 信任短条 ================= */
.trust-strip {
  width: min(1280px, 100%);
  margin: 0 auto 34px;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}
.trust-strip__item {
  padding: 20px 22px;
  border-radius: 24px;
  background: rgba(255,255,255,0.58);
  border: 1px solid rgba(203, 213, 225, 0.35);
  backdrop-filter: blur(10px);
}
.trust-strip__item strong {
  display: block;
  font-size: 16px;
  margin-bottom: 8px;
}
.trust-strip__item span {
  display: block;
  color: var(--text-muted);
  font-size: 13px;
  line-height: 1.7;
}

/* ================= 核心价值条 ================= */
.value-strip {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px;
  margin-bottom: 80px;
}
.value-card {
  background: rgba(255,255,255,0.6); backdrop-filter: blur(10px);
  border: 1px solid var(--border-color); border-radius: 24px;
  padding: 32px; transition: all 0.4s ease;
}
.value-icon {
  width: 56px;
  height: 56px;
  margin-bottom: 16px;
  border-radius: 18px;
  background: rgba(16, 185, 129, 0.1);
  color: var(--primary-dark);
  display: flex;
  align-items: center;
  justify-content: center;
}
.value-icon svg {
  width: 28px;
  height: 28px;
}
.value-card strong { display: block; font-size: 20px; margin-bottom: 12px; }
.value-card span { font-size: 14px; color: var(--text-muted); line-height: 1.6; }
.hover-lift:hover {
  transform: translateY(-8px);
  background: white;
  box-shadow: 0 20px 40px rgba(0,0,0,0.04);
  border-color: rgba(16, 185, 129, 0.3);
}

/* ================= 通用 Section 头 ================= */
.section-shell { padding: 60px 0; }
.section-head {
  display: flex; justify-content: space-between; align-items: flex-end;
  margin-bottom: 48px; gap: 40px;
}
.section-head__eyebrow {
  color: var(--primary); font-weight: 700; font-size: 13px;
  text-transform: uppercase; letter-spacing: 1px; display: block; margin-bottom: 8px;
}
.section-head h2 { font-size: 36px; line-height: 1.2; font-weight: 800; }
.section-head p { max-width: 480px; color: var(--text-muted); line-height: 1.7; }

/* ================= 产品展示网格 ================= */
.showcase-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 32px;
}
.showcase-card {
  background: white; border-radius: 32px; overflow: hidden;
  border: 1px solid var(--border-color);
  box-shadow: 0 10px 30px rgba(0,0,0,0.02);
  transition: all 0.4s ease;
}
.showcase-card__image { position: relative; height: 320px; overflow: hidden; }
.img-zoom-wrapper { width: 100%; height: 100%; transition: transform 0.6s ease; }
.img-zoom-wrapper img { width: 100%; height: 100%; object-fit: cover; }
.showcase-card__badge {
  position: absolute; top: 20px; left: 20px;
  background: rgba(255,255,255,0.9); backdrop-filter: blur(4px);
  padding: 6px 14px; border-radius: 999px;
  font-size: 12px; font-weight: 600; color: var(--text-main);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.showcase-card__copy { padding: 32px; }
.showcase-card__copy strong { font-size: 24px; display: block; margin-bottom: 12px; }
.showcase-card__copy p { color: var(--text-muted); line-height: 1.6; }
.hover-scale:hover { box-shadow: 0 24px 48px rgba(0,0,0,0.06); transform: translateY(-4px); }
.hover-scale:hover .img-zoom-wrapper { transform: scale(1.05); }

/* ================= 合作流程 ================= */
.process-shell {
  padding-top: 16px;
}
.process-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}
.process-card {
  padding: 28px;
  border-radius: 28px;
  background: linear-gradient(180deg, rgba(255,255,255,0.82) 0%, rgba(255,255,255,0.64) 100%);
  border: 1px solid rgba(203, 213, 225, 0.4);
  box-shadow: 0 16px 32px rgba(0,0,0,0.03);
}
.process-card__index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  margin-bottom: 20px;
  border-radius: 14px;
  background: rgba(16, 185, 129, 0.12);
  color: var(--primary-dark);
  font-size: 15px;
  font-weight: 700;
}
.process-card strong {
  display: block;
  font-size: 22px;
  margin-bottom: 12px;
}
.process-card p {
  color: var(--text-muted);
  line-height: 1.8;
}

/* ================= 平台能力区 ================= */
.feature-shell { margin-top: 40px; }
.feature-content {
  background: #ffffff; border-radius: 40px; padding: 60px;
  display: grid; grid-template-columns: 400px 1fr; gap: 60px;
  box-shadow: 0 20px 40px rgba(0,0,0,0.02);
  border: 1px solid var(--border-color);
}
.feature-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 40px; }
.feature-item { display: flex; gap: 20px; }
.feat-icon {
  width: 48px; height: 48px; flex-shrink: 0;
  background: #f1f5f9; border-radius: 16px;
  display: flex; align-items: center; justify-content: center;
  color: var(--primary-dark);
}
.feat-icon svg {
  width: 24px;
  height: 24px;
}
.feature-item strong { display: block; font-size: 18px; margin-bottom: 8px; }
.feature-item p { color: var(--text-muted); line-height: 1.6; font-size: 14px; }

/* ================= 联系合作卡片 ================= */
.contact-shell { padding-bottom: 80px; }
.contact-card {
  display: grid; grid-template-columns: 1fr 360px;
  background: white; border-radius: 40px; overflow: hidden;
  box-shadow: 0 24px 50px rgba(16, 185, 129, 0.08);
  border: 1px solid rgba(16, 185, 129, 0.2);
}
.contact-copy { padding: 60px; }
.contact-copy h2 { font-size: 36px; margin: 12px 0 20px; }
.contact-copy p { font-size: 16px; color: var(--text-muted); margin-bottom: 40px; max-width: 500px;}
.contact-list { display: grid; gap: 20px; margin-bottom: 40px; }
.contact-item {
  display: flex; align-items: center; gap: 16px;
  padding: 20px; border-radius: 20px;
  background: #f8fafc; border: 1px solid transparent;
  transition: all 0.3s;
}
.contact-item__icon {
  width: 48px; height: 48px; background: white; border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  color: var(--primary-dark);
  box-shadow: 0 4px 10px rgba(0,0,0,0.02);
}
.contact-item__icon svg {
  width: 22px;
  height: 22px;
}
.contact-item__info span { display: block; font-size: 13px; color: var(--text-muted); margin-bottom: 4px;}
.contact-item__info strong { font-size: 16px; }
.contact-actions { display: flex; gap: 16px; }
.contact-side {
  position: relative; padding: 60px 40px;
  display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;
  color: white; overflow: hidden;
}
.contact-side__bg {
  position: absolute; inset: 0;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  z-index: 1;
}
.contact-side__bg::after {
  content: ''; position: absolute; inset: 0;
  background: radial-gradient(circle at center, rgba(16, 185, 129, 0.4) 0%, transparent 70%);
}
.contact-side__content { position: relative; z-index: 2; }
.contact-side__logo {
  width: 80px; height: 80px; background: rgba(255,255,255,0.1); backdrop-filter: blur(10px);
  border-radius: 24px; margin: 0 auto 24px;
  display: flex; align-items: center; justify-content: center; border: 1px solid rgba(255,255,255,0.2);
}
.contact-side__logo img { width: 100%; height: 100%; object-fit: cover; border-radius: 24px;}
.contact-side__logo svg { width: 40px; height: 40px; }
.contact-side strong { font-size: 24px; display: block; margin-bottom: 12px; }
.contact-side p { color: rgba(255,255,255,0.7); line-height: 1.6; }

/* ================= 页脚 ================= */
.ad-footer { border-top: 1px solid var(--border-color); padding: 30px 0; }
.footer-content { display: flex; justify-content: space-between; align-items: center; color: var(--text-muted); font-size: 14px; }
.footer-tech { display: flex; align-items: center; gap: 8px; }

/* ================= 动画特效 Keyframes ================= */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes float {
  0% { transform: translateY(0px); }
  50% { transform: translateY(-15px); }
  100% { transform: translateY(0px); }
}
@keyframes pulse-ring {
  0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
  70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
  100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}
@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
@keyframes pulse-glow {
  0% { transform: scale(1); opacity: 0.4; }
  100% { transform: scale(1.1); opacity: 0.7; }
}

/* 动画触发类 */
.fade-in-down { animation: fadeInUp 0.8s ease backwards; }
.slide-up { animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) backwards; }
.slide-up-delayed { animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.2s backwards; }
.float-anim { animation: float 6s ease-in-out infinite; }
.float-anim-delayed { animation: float 6s ease-in-out 3s infinite; }
.pulse-btn { animation: pulse-ring 2s infinite; }

/* ================= 响应式适配 ================= */
@media (max-width: 1200px) {
  .hero-shell { grid-template-columns: 1fr; gap: 40px; }
  .hero-visual { max-width: 800px; margin: 0 auto; }
  .feature-content { grid-template-columns: 1fr; padding: 40px; }
  .feature-text { text-align: center; }
  .feature-text p { margin: 0 auto; }
  .trust-strip,
  .process-grid { grid-template-columns: 1fr 1fr; }
}
@media (max-width: 900px) {
  .value-strip, .showcase-grid, .trust-strip, .process-grid { grid-template-columns: 1fr; }
  .contact-card { grid-template-columns: 1fr; }
  .contact-side { padding: 40px; }
}
@media (max-width: 600px) {
  .ad-page { padding: 16px; }
  .section-head { flex-direction: column; align-items: flex-start; gap: 16px; }
  .hero-visual { grid-template-columns: 1fr; }
  .hero-visual__panel--main { height: 320px; }
  .hero-visual__side { display: none; /* 移动端隐藏侧边小图以保持清爽 */ }
  .hero-stats { grid-template-columns: 1fr; gap: 16px; }
  .hero-points { margin-bottom: 24px; }
  .hero-actions, .contact-actions { flex-direction: column; width: 100%; }
  .btn-large { width: 100%; }
  .feature-grid { grid-template-columns: 1fr; }
  .contact-copy { padding: 30px 20px; }
  .footer-content { flex-direction: column; gap: 16px; text-align: center; }
}
</style>
