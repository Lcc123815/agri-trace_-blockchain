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
          const parsed = await pickQrImageAndDecode()
          resolve(parsed)
        } catch (error) {
          reject(error)
        }
      },
    })
  })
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
    throw new Error('当前 H5 环境不支持直接扫码，请改用手机浏览器或手动输入编号')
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

function isH5() {
  return typeof window !== 'undefined'
}
