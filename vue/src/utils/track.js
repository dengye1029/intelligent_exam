export const trackEvent = (eventName, payload = {}) => {
  try {
    const detail = {
      eventName,
      payload,
      ts: Date.now()
    }
    window.dispatchEvent(new CustomEvent('track', { detail }))
  } catch (e) {
  }
}

