<script>
export default {
  onLaunch() {},
  onShow() {},
  onHide() {},
}
</script>

<style lang="scss">
page {
  background: linear-gradient(180deg, #f4fbf7 0%, #f8fcfb 52%, #f6faf8 100%);
  color: #1f2420;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

.page-shell {
  min-height: 100vh;
  padding: 26rpx 24rpx 40rpx;
}

.hero-panel {
  border-radius: 24rpx;
  padding: 10rpx 4rpx 8rpx;
  background: transparent;
  box-shadow: none;
  color: #1f2420;
}

.hero-chip {
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
  padding: 0 0 10rpx;
  border-radius: 999rpx;
  background: transparent;
  border: 0;
  font-size: 20rpx;
  letter-spacing: 1rpx;
  color: #8b9089;
}

.hero-title {
  margin-top: 6rpx;
  font-size: 40rpx;
  line-height: 1.24;
  font-weight: 700;
  letter-spacing: 0;
}

.hero-desc {
  margin-top: 14rpx;
  max-width: 620rpx;
  font-size: 22rpx;
  line-height: 1.8;
  color: #858b84;
}

.hero-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12rpx;
  margin-top: 24rpx;
}

.hero-metric {
  padding: 16rpx 18rpx;
  border-radius: 18rpx;
  background: #eff1ec;
}

.hero-metric__label {
  font-size: 20rpx;
  color: #90948e;
}

.hero-metric__value {
  margin-top: 8rpx;
  font-size: 27rpx;
  font-weight: 600;
}

.surface-card {
  margin-top: 22rpx;
  background: rgba(252, 254, 253, 0.94);
  border: 1rpx solid #e4eee8;
  border-radius: 22rpx;
  padding: 24rpx 22rpx;
  box-shadow: 0 8rpx 24rpx rgba(40, 45, 41, 0.04);
}

.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
}

.section-title {
  font-size: 30rpx;
  line-height: 1.3;
  font-weight: 700;
  color: #203024;
}

.section-desc {
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.72;
  color: #7a8079;
}

.section-tag {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #edf7f2;
  font-size: 20rpx;
  color: #719282;
  white-space: nowrap;
}

.field {
  margin-top: 24rpx;
}

.label {
  display: flex;
  align-items: center;
  gap: 10rpx;
  font-size: 24rpx;
  font-weight: 600;
  color: #323731;
}

.required {
  color: #c55c4e;
}

.helper-text {
  margin-top: 8rpx;
  font-size: 21rpx;
  line-height: 1.6;
  color: #90958e;
}

.input,
.textarea {
  box-sizing: border-box;
  display: block;
  width: 100%;
  margin-top: 14rpx;
  min-height: 84rpx;
  padding: 18rpx 2rpx 14rpx;
  border-radius: 0;
  background: transparent;
  border: 0;
  border-bottom: 2rpx solid #d8ddd5;
  font-size: 27rpx;
  line-height: 1.4;
  color: #233226;
  outline: none;
  appearance: none;
  -webkit-appearance: none;
}

.textarea {
  min-height: 188rpx;
  padding: 16rpx 14rpx;
  border-radius: 16rpx;
  border: 1rpx solid #e2e5de;
  background: #f8f9f5;
  line-height: 1.7;
  white-space: pre-wrap;
}

.input:focus {
  border-bottom-color: #7eb8c4;
}

.textarea:focus {
  border-color: #9dcfbc;
}

.action-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16rpx;
  margin-top: 24rpx;
}

.primary-btn,
.ghost-btn,
.soft-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 76rpx;
  border-radius: 16rpx;
  font-size: 24rpx;
  font-weight: 600;
}

.primary-btn {
  background: #242824;
  color: #fffdf4;
  box-shadow: none;
}

.ghost-btn {
  background: #edf7f2;
  color: #4d7b68;
}

.soft-btn {
  background: #edf7f2;
  color: #4d7b68;
  border: 0;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #edf7f2;
  color: #5f8876;
  font-size: 20rpx;
  font-weight: 600;
}

.mini-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14rpx;
  margin-top: 22rpx;
}

.mini-card {
  padding: 18rpx 18rpx 20rpx;
  border-radius: 18rpx;
  background: #f3f4ef;
}

.mini-card__label {
  font-size: 21rpx;
  color: #7a877a;
}

.mini-card__value {
  margin-top: 8rpx;
  font-size: 27rpx;
  font-weight: 600;
  color: #223125;
}

.list-stack {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-top: 22rpx;
}

.empty-block {
  margin-top: 22rpx;
  padding: 28rpx 22rpx;
  border-radius: 18rpx;
  background: #f1f3ee;
  font-size: 23rpx;
  color: #738172;
  text-align: center;
}

.subtle-text {
  font-size: 22rpx;
  color: #7f8c80;
}
</style>
