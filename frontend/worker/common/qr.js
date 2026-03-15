/*
2026-03-12
扫码结果可能是纯商品编号，也可能是后端生成的带 query/hash 的完整链接。
业务页只关心 product_code 和 stage，所以统一在这里解析，避免各页重复写兼容逻辑。
*/
export function parseScanPayload(rawValue) {
  const value = String(rawValue || '').trim()
  if (!value) {
    return { productCode: '', stage: '' }
  }

  if (!/^https?:\/\//.test(value)) {
    return { productCode: value, stage: '' }
  }

  const [head, hashPart = ''] = value.split('#')
  const directQuery = getQueryPart(head)
  const hashQuery = getQueryPart(hashPart)
  const params = new URLSearchParams([directQuery, hashQuery].filter(Boolean).join('&'))

  return {
    productCode: params.get('product_code') || params.get('productCode') || '',
    stage: params.get('stage') || '',
  }
}

function getQueryPart(value) {
  const queryIndex = value.indexOf('?')
  if (queryIndex === -1) {
    return ''
  }
  return value.slice(queryIndex + 1)
}

/*
2026-03-12
uni.scanCode 在 H5 尤其是桌面浏览器里经常不可用。
这里统一做降级：先尝试原生扫码，失败后在 H5 改为选择二维码图片并用浏览器能力解析。
*/
export function scanPayloadWithFallback() {
  return new Promise((resolve, reject) => {
    uni.scanCode({
      onlyFromCamera: true,
      success: ({ result }) => {
        resolve(parseScanPayload(result))
      },
      fail: async () => {
        if (!isH5()) {
          reject(new Error('当前环境扫码失败'))
          return
        }

        try {
          const parsed = await scanQrByBrowserCameraOrImage()
          resolve(parsed)
        } catch (error) {
          reject(error)
        }
      },
    })
  })
}

async function scanQrByBrowserCameraOrImage() {
  /*
  2026-03-15
  H5 里优先走浏览器摄像头实时扫码，这样手机浏览器和桌面带摄像头场景都能直接扫。
  只有浏览器确实不支持实时识别时，才退回到“选二维码图片识别”，避免首页按钮名叫扫码却只能选图。
  修改这里时要注意：
  1. 不要影响非 H5 端，原生端仍优先交给 uni.scanCode。
  2. 关闭弹层后必须释放摄像头流，否则浏览器会一直占着摄像头权限。
  */
  if (supportsBrowserLiveScan()) {
    try {
      return await scanQrByBrowserCamera()
    } catch (error) {
      if (!isUserCancelledError(error)) {
        console.warn('[qr] browser live scan failed, fallback to image decode', error)
      } else {
        throw error
      }
    }
  }

  return pickQrImageAndDecode()
}

async function pickQrImageAndDecode() {
  const chooseResult = await new Promise((resolve, reject) => {
    uni.chooseImage({
      count: 1,
      success: resolve,
      fail: reject,
    })
  })

  const filePath = chooseResult?.tempFilePaths?.[0]
  if (!filePath) {
    throw new Error('未选择二维码图片')
  }

  const rawText = await decodeQrByBarcodeDetector(filePath)
  if (!rawText) {
    throw new Error('未识别到二维码，请换一张清晰图片')
  }

  return parseScanPayload(rawText)
}

async function decodeQrByBarcodeDetector(imageUrl) {
  if (!isH5() || typeof window.BarcodeDetector === 'undefined') {
    throw new Error('当前浏览器不支持二维码识别，请手动输入编号')
  }

  const detector = new window.BarcodeDetector({ formats: ['qr_code'] })
  const image = await loadImage(imageUrl)
  const results = await detector.detect(image)
  return results?.[0]?.rawValue || ''
}

function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.onload = () => resolve(img)
    img.onerror = reject
    img.src = src
  })
}

function supportsBrowserLiveScan() {
  return isH5() && !!window.BarcodeDetector && !!navigator.mediaDevices?.getUserMedia
}

function isUserCancelledError(error) {
  return error?.message === '已取消扫码'
}

async function scanQrByBrowserCamera() {
  const stream = await navigator.mediaDevices.getUserMedia({
    video: {
      facingMode: { ideal: 'environment' },
    },
    audio: false,
  })

  return new Promise((resolve, reject) => {
    const detector = new window.BarcodeDetector({ formats: ['qr_code'] })
    const overlay = document.createElement('div')
    const panel = document.createElement('div')
    const title = document.createElement('div')
    const tip = document.createElement('div')
    const scanBox = document.createElement('div')
    const scanLine = document.createElement('div')
    const actions = document.createElement('div')
    const cancelBtn = document.createElement('button')
    const imageBtn = document.createElement('button')
    const video = document.createElement('video')

    let stopped = false
    let rafId = 0

    overlay.style.cssText = [
      'position:fixed',
      'inset:0',
      'z-index:9999',
      'background:rgba(10,24,18,0.82)',
      'display:flex',
      'align-items:center',
      'justify-content:center',
      'padding:24px',
      'box-sizing:border-box',
    ].join(';')

    panel.style.cssText = [
      'width:min(92vw,420px)',
      'border-radius:24px',
      'overflow:hidden',
      'background:#f6fbf7',
      'box-shadow:0 24px 70px rgba(0,0,0,0.28)',
      'border:1px solid rgba(217,236,226,0.9)',
    ].join(';')

    title.textContent = '请将二维码放入框内'
    title.style.cssText = 'padding:18px 20px 6px;font-size:18px;font-weight:700;color:#17382d;text-align:center;'

    tip.textContent = '优先使用浏览器摄像头实时识别，识别不到时可改为选图片。'
    tip.style.cssText = 'padding:0 20px 14px;font-size:13px;line-height:1.6;color:#6e8b80;text-align:center;'

    video.setAttribute('playsinline', 'true')
    video.setAttribute('autoplay', 'true')
    video.muted = true
    video.srcObject = stream
    video.style.cssText = 'display:block;width:100%;aspect-ratio:3/4;object-fit:cover;background:#091310;'

    scanBox.style.cssText = [
      'position:absolute',
      'left:50%',
      'top:50%',
      'width:62%',
      'aspect-ratio:1',
      'transform:translate(-50%,-50%)',
      'border:2px solid rgba(229,244,236,0.96)',
      'border-radius:24px',
      'box-shadow:0 0 0 9999px rgba(9,19,16,0.28)',
    ].join(';')

    scanLine.style.cssText = [
      'position:absolute',
      'left:10%',
      'right:10%',
      'top:14%',
      'height:2px',
      'background:linear-gradient(90deg, transparent, #30c48d, transparent)',
      'box-shadow:0 0 12px rgba(48,196,141,0.8)',
      'animation:qr-scan-line 2.2s ease-in-out infinite',
    ].join(';')

    actions.style.cssText = 'display:flex;gap:12px;padding:16px 18px 18px;background:#f6fbf7;'

    imageBtn.type = 'button'
    imageBtn.textContent = '选图片'
    imageBtn.style.cssText = baseButtonStyle('#ffffff', '#d8e8df', '#547266')

    cancelBtn.type = 'button'
    cancelBtn.textContent = '取消'
    cancelBtn.style.cssText = baseButtonStyle('#1f9d74', '#1f9d74', '#ffffff')

    const previewWrap = document.createElement('div')
    previewWrap.style.cssText = 'position:relative;'

    ensureScanStyles()
    previewWrap.appendChild(video)
    previewWrap.appendChild(scanBox)
    scanBox.appendChild(scanLine)
    actions.appendChild(imageBtn)
    actions.appendChild(cancelBtn)
    panel.appendChild(title)
    panel.appendChild(tip)
    panel.appendChild(previewWrap)
    panel.appendChild(actions)
    overlay.appendChild(panel)
    document.body.appendChild(overlay)

    const stop = () => {
      if (stopped) {
        return
      }
      stopped = true
      if (rafId) {
        cancelAnimationFrame(rafId)
      }
      stream.getTracks().forEach((track) => track.stop())
      overlay.remove()
    }

    const failAndClose = (error) => {
      stop()
      reject(error)
    }

    const resolveAndClose = (rawValue) => {
      stop()
      resolve(parseScanPayload(rawValue))
    }

    cancelBtn.onclick = () => failAndClose(new Error('已取消扫码'))
    overlay.onclick = (event) => {
      if (event.target === overlay) {
        failAndClose(new Error('已取消扫码'))
      }
    }
    imageBtn.onclick = async () => {
      stop()
      try {
        resolve(await pickQrImageAndDecode())
      } catch (error) {
        reject(error)
      }
    }

    video.onloadedmetadata = async () => {
      try {
        await video.play()
      } catch (error) {
        failAndClose(new Error('摄像头启动失败，请检查浏览器权限'))
        return
      }

      const detect = async () => {
        if (stopped) {
          return
        }

        try {
          const results = await detector.detect(video)
          const rawValue = results?.[0]?.rawValue
          if (rawValue) {
            resolveAndClose(rawValue)
            return
          }
        } catch (error) {
          failAndClose(new Error('当前浏览器无法识别摄像头画面中的二维码'))
          return
        }

        rafId = requestAnimationFrame(detect)
      }

      rafId = requestAnimationFrame(detect)
    }

    video.onerror = () => failAndClose(new Error('摄像头画面加载失败'))
  })
}

function ensureScanStyles() {
  if (document.getElementById('qr-scan-overlay-style')) {
    return
  }

  const style = document.createElement('style')
  style.id = 'qr-scan-overlay-style'
  style.textContent = `
    @keyframes qr-scan-line {
      0% { top: 14%; opacity: .35; }
      50% { top: calc(86% - 2px); opacity: 1; }
      100% { top: 14%; opacity: .35; }
    }
  `
  document.head.appendChild(style)
}

function baseButtonStyle(background, borderColor, color) {
  return [
    'flex:1',
    'height:44px',
    'border-radius:14px',
    `background:${background}`,
    `border:1px solid ${borderColor}`,
    `color:${color}`,
    'font-size:15px',
    'font-weight:600',
  ].join(';')
}

function isH5() {
  return typeof window !== 'undefined'
}
