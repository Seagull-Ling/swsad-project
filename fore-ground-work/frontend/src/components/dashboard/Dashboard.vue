<template>
<div class="dashboard-container">
  <div class="page-header">
    <h2 class="page-title">数据板</h2>
    <p class="page-desc">
      问卷整体统计概览
      <a-tag v-if="isAdmin" color="red">管理员模式</a-tag>
      <a-tag v-else color="blue">用户模式</a-tag>
    </p>
  </div>

  <a-spin :spinning="loading">
    <div class="stats-cards">
      <a-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon stat-blue">
            <a-icon type="file-text" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ summary.total_papers || 0 }}</div>
            <div class="stat-label">问卷总数</div>
          </div>
        </div>
      </a-card>

      <a-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon stat-green">
            <a-icon type="check-circle" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ summary.published_papers || 0 }}</div>
            <div class="stat-label">已发布问卷</div>
          </div>
        </div>
      </a-card>

      <a-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon stat-orange">
            <a-icon type="edit" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ summary.draft_papers || 0 }}</div>
            <div class="stat-label">草稿问卷</div>
          </div>
        </div>
      </a-card>

      <a-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon stat-purple">
            <a-icon type="team" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ summary.unique_users || 0 }}</div>
            <div class="stat-label">参与用户数</div>
          </div>
        </div>
      </a-card>

      <a-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon stat-cyan">
            <a-icon type="form" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ summary.total_submissions || 0 }}</div>
            <div class="stat-label">提交总数</div>
          </div>
        </div>
      </a-card>

      <a-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon stat-red">
            <a-icon type="warning" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ summary.duplicate_submissions || 0 }}</div>
            <div class="stat-label">异常提交</div>
          </div>
        </div>
      </a-card>
    </div>

    <div class="chart-section">
      <a-row :gutter="16">
        <a-col :span="12">
          <a-card title="问卷分类统计" :bordered="false">
            <div class="category-list">
              <div v-for="cat in categoryStats" :key="cat.code" class="category-item">
                <span class="cat-name">{{ cat.name }}</span>
                <div class="cat-bar">
                  <div class="cat-bar-fill" :style="{ width: getBarWidth(cat.count) + '%' }"></div>
                </div>
                <span class="cat-count">{{ cat.count }}</span>
              </div>
            </div>
          </a-card>
        </a-col>

        <a-col :span="12">
          <a-card title="近7天趋势" :bordered="false">
            <div class="trend-chart">
              <div class="trend-header">
                <span class="trend-label">提交量</span>
                <span class="trend-label">创建问卷</span>
              </div>
              <div class="trend-bars">
                <div v-for="day in last7Days" :key="day.date" class="trend-day">
                  <div class="trend-bar-group">
                    <div class="trend-bar">
                      <div 
                        class="trend-bar-fill blue" 
                        :style="{ height: getTrendHeight(day.submissions, 'submissions') + '%' }"
                      ></div>
                    </div>
                    <div class="trend-bar">
                      <div 
                        class="trend-bar-fill green" 
                        :style="{ height: getTrendHeight(day.papers_created, 'papers') + '%' }"
                      ></div>
                    </div>
                  </div>
                  <div class="trend-date">{{ day.date.split('-')[2] }}</div>
                </div>
              </div>
            </div>
          </a-card>
        </a-col>
      </a-row>
    </div>

    <div class="quick-actions">
      <a-card title="快捷操作" :bordered="false">
        <a-row :gutter="16">
          <a-col :span="6">
            <a-button type="primary" block icon="line-chart" @click="goToAnalysis">
              高级统计分析
            </a-button>
          </a-col>
          <a-col :span="6">
            <a-button block icon="database" @click="goToDataCleaning">
              数据清洗
            </a-button>
          </a-col>
          <a-col :span="6">
            <a-button block icon="plus" @click="goToCreateQn">
              创建问卷
            </a-button>
          </a-col>
          <a-col :span="6">
            <a-button block icon="reload" @click="refresh">
              刷新数据
            </a-button>
          </a-col>
        </a-row>
      </a-card>
    </div>

    <div class="my-papers-section" v-if="myPapers.length > 0">
      <a-card title="我的问卷统计" :bordered="false">
        <a-table
          :columns="columns"
          :dataSource="myPapers"
          rowKey="id"
          :pagination="{ pageSize: 5 }"
        >
          <span slot="status" slot-scope="status">
            <a-tag :color="getStatusColor(status)">
              {{ getStatusName(status) }}
            </a-tag>
          </span>
          <span slot="action" slot-scope="text, record">
            <a @click="viewStatistics(record)">查看统计</a>
          </span>
        </a-table>
      </a-card>
    </div>
  </a-spin>
</div>
</template>

<script>
import axios from 'axios'
import { mapState } from 'vuex'

export default {
  data: function () {
    return {
      loading: true,
      isAdmin: false,
      summary: {},
      categoryStats: [],
      last7Days: [],
      myPapers: [],
      columns: [
        { title: '问卷名称', dataIndex: 'title', key: 'title' },
        { title: '状态', dataIndex: 'status', key: 'status', scopedSlots: { customRender: 'status' } },
        { title: '参与人数', dataIndex: 'total_responses', key: 'total_responses' },
        { title: '创建时间', dataIndex: 'created_at', key: 'created_at' },
        { title: '操作', key: 'action', scopedSlots: { customRender: 'action' } }
      ]
    }
  },
  computed: {
    ...mapState(['userInfo'])
  },
  created: function () {
    this.loadDashboard()
  },
  methods: {
    loadDashboard: function () {
      this.loading = true
      axios
        .post('/paper/dashboard/overview/', {})
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.isAdmin = resp.is_admin
            this.summary = resp.summary
            this.categoryStats = resp.category_stats
            this.last7Days = resp.last_7_days
            this.loadMyPapers()
          }
        })
        .catch((error) => this.$message.error(error))
    },
    loadMyPapers: function () {
      axios
        .post('/paper/query/', {
          username: this.userInfo
        })
        .then((response) => {
          var resp = response.data
          if (resp.code === 2) {
            this.myPapers = resp.paper_list.filter(p => p.creater === this.userInfo)
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.loading = false
        })
    },
    getStatusColor: function (status) {
      const colors = {
        'draft': 'orange',
        'published': 'green',
        'closed': 'default'
      }
      return colors[status] || 'default'
    },
    getStatusName: function (status) {
      const names = {
        'draft': '草稿',
        'published': '已发布',
        'closed': '已关闭'
      }
      return names[status] || status
    },
    getBarWidth: function (count) {
      const maxCount = Math.max(...this.categoryStats.map(c => c.count), 1)
      return (count / maxCount * 100) || 0
    },
    getTrendHeight: function (value, type) {
      if (type === 'submissions') {
        const maxVal = Math.max(...this.last7Days.map(d => d.submissions), 1)
        return (value / maxVal * 100) || 0
      } else {
        const maxVal = Math.max(...this.last7Days.map(d => d.papers_created), 1)
        return (value / maxVal * 100) || 0
      }
    },
    viewStatistics: function (paper) {
      this.$router.push({
        name: 'paperStatistics',
        params: { paperId: paper.id }
      })
    },
    goToAnalysis: function () {
      this.$router.push('/guide/analysis')
    },
    goToDataCleaning: function () {
      this.$router.push('/guide/dataCleaning')
    },
    goToCreateQn: function () {
      this.$router.push('/guide/newQn')
    },
    refresh: function () {
      this.loadDashboard()
    }
  }
}
</script>

<style scoped>
.dashboard-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
}

.page-title {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #1890ff;
}

.page-desc {
  margin: 0;
  color: #666;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 8px;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: white;
}

.stat-blue {
  background: linear-gradient(135deg, #1890ff, #36cfc9);
}

.stat-green {
  background: linear-gradient(135deg, #52c41a, #95de64);
}

.stat-orange {
  background: linear-gradient(135deg, #fa8c16, #ffc53d);
}

.stat-purple {
  background: linear-gradient(135deg, #722ed1, #b37feb);
}

.stat-cyan {
  background: linear-gradient(135deg, #13c2c2, #5cdbd3);
}

.stat-red {
  background: linear-gradient(135deg, #f5222d, #ff7875);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-top: 4px;
}

.chart-section {
  margin-bottom: 20px;
}

.category-list {
  max-height: 300px;
  overflow-y: auto;
}

.category-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.category-item:last-child {
  border-bottom: none;
}

.cat-name {
  width: 100px;
  flex-shrink: 0;
  font-weight: 500;
}

.cat-bar {
  flex: 1;
  height: 24px;
  background: #f0f0f0;
  border-radius: 12px;
  overflow: hidden;
}

.cat-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #1890ff, #36cfc9);
  border-radius: 12px;
  transition: width 0.5s;
}

.cat-count {
  width: 50px;
  text-align: right;
  font-weight: bold;
  color: #1890ff;
}

.trend-chart {
  height: 280px;
  display: flex;
  flex-direction: column;
}

.trend-header {
  display: flex;
  justify-content: flex-end;
  gap: 24px;
  margin-bottom: 16px;
}

.trend-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #666;
}

.trend-label::before {
  content: '';
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

.trend-label:nth-child(1)::before {
  background: #1890ff;
}

.trend-label:nth-child(2)::before {
  background: #52c41a;
}

.trend-bars {
  flex: 1;
  display: flex;
  align-items: flex-end;
  gap: 8px;
}

.trend-day {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
}

.trend-bar-group {
  flex: 1;
  display: flex;
  align-items: flex-end;
  gap: 4px;
  width: 100%;
}

.trend-bar {
  flex: 1;
  height: 100%;
  display: flex;
  align-items: flex-end;
}

.trend-bar-fill {
  width: 100%;
  border-radius: 4px 4px 0 0;
  transition: height 0.5s;
}

.trend-bar-fill.blue {
  background: linear-gradient(180deg, #1890ff, #91d5ff);
}

.trend-bar-fill.green {
  background: linear-gradient(180deg, #52c41a, #b7eb8f);
}

.trend-date {
  font-size: 12px;
  color: #666;
  margin-top: 8px;
}

.quick-actions {
  margin-bottom: 20px;
}

.my-papers-section {
  margin-top: 20px;
}
</style>
