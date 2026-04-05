<script setup>
</script>

<style lang="scss">
page {
  background:
    radial-gradient(circle at top, rgba(64, 156, 255, 0.14), transparent 34%),
    linear-gradient(180deg, #f5f9ff 0%, #edf4ff 100%);
  color: #1f2f43;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

.page-shell {
  min-height: 100vh;
  padding: 28rpx;
}

.card {
  background: #ffffff;
  border-radius: 28rpx;
  padding: 28rpx;
  box-shadow: 0 18rpx 48rpx rgba(26, 79, 148, 0.08);
}

.surface-card {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(247, 250, 255, 0.98) 100%);
  border: 1rpx solid #e0ebfa;
  border-radius: 28rpx;
  padding: 28rpx;
  box-shadow: 0 18rpx 40rpx rgba(29, 87, 157, 0.06);
}

.section-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #1f2f43;
}

.section-desc {
  margin-top: 10rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: #75869a;
}

.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18rpx;
}

.section-tag {
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: #edf5ff;
  color: #377ce8;
  font-size: 22rpx;
}

.primary-btn {
  height: 88rpx;
  border-radius: 22rpx;
  background: linear-gradient(135deg, #1877ff, #2ab1ff);
  color: #ffffff;
  font-size: 30rpx;
  font-weight: 600;
}

.ghost-btn {
  height: 84rpx;
  border-radius: 22rpx;
  background: #edf5ff;
  color: #1877ff;
  font-size: 28rpx;
}

.input {
  margin-top: 16rpx;
  min-height: 84rpx;
  padding: 22rpx 24rpx;
  border-radius: 20rpx;
  background: #f6f9ff;
  font-size: 28rpx;
  color: #1f2f43;
}

.label {
  font-size: 26rpx;
  font-weight: 500;
  color: #31465f;
}

.list-stack {
  display: grid;
  gap: 18rpx;
  margin-top: 22rpx;
}

.empty-block {
  padding: 24rpx;
  border-radius: 22rpx;
  background: #f6f9ff;
  color: #7a8da3;
  font-size: 24rpx;
  line-height: 1.7;
}
</style>
