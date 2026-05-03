<template>
<div class="paper-stats-container">
  <div class="page-header">
    <a-button type="link" @click="goBack">
      <a-icon type="left" />
      返回
    </a-button>
    <h2 class="page-title">{{ paper.title || '问卷统计' }}</h2>
  </div>

  <a-spin :spinning="loading">
    <div class="summary-cards" v-if="summary">
      <a-card class="summary-card">
        <div class="summary-item">
          <span class="summary-label">总提交数</span>
          <span class="summary-value">{{ summary.total_submissions }}</span>
        </div>
      </a-card>
      <a-card class="summary-card">
        <div class="summary-item">
          <span class="summary-label">参与用户</span>
          <span class="summary-value">{{ summary.unique_users }}</span>
        </div>
      </a-card>
      <a-card class="summary-card">
        <div class="summary-item">
          <span class="summary-label">异常提交</span>
          <span class="summary-value danger">{{ summary.duplicate_count }}</span>
        </div>
      </a-card>
    </div>

    <div class="trend-section" v-if="submissionTrend.length > 0">
      <a-card title="提交趋势" :bordered="false">
        <div class="trend-bars">
          <div v-for="day in submissionTrend" :key="day.date" class="trend-day">
            <div class="trend-bar">
              <div 
                class="trend-bar-fill" 
                :style="{ height: getTrendHeight(day.count) + '%' }"
              >
                <span class="trend-count">{{ day.count }}</span>
              </div>
            </div>
            <div class="trend-date">{{ day.date }}</div>
          </div>
        </div>
      </a-card>
    </div>

    <div class="questions-section">
      <a-card title="题目统计" :bordered="false">
        <a-tabs v-if="selectQuestions.length > 0 || fillQuestions.length > 0">
          <a-tab-pane key="select" tab="选择题统计">
            <div v-for="q in selectQuestions" :key="q.id" class="question-stat">
              <div class="question-header">
                <h4 class="question-title">{{ q.title }}</h4>
                <div class="question-meta">
                  <a-tag :color="q.type === 'rating' ? 'purple' : 'blue'">
                    {{ q.type_name }}
                  </a-tag>
                  <span class="meta-text">共 {{ q.total_votes }} 人回答</span>
                  <span v-if="q.average_rating !== null" class="meta-text rating">
                    平均分：<strong>{{ q.average_rating }}</strong>
                  </span>
                </div>
              </div>
              <div class="options-list">
                <div v-for="opt in q.options" :key="opt.id" class="option-item">
                  <div class="option-info">
                    <span class="option-text">{{ opt.text }}</span>
                    <span class="option-count">{{ opt.vote_num }} 票</span>
                  </div>
                  <div class="option-bar">
                    <div 
                      class="option-bar-fill" 
                      :style="{ width: opt.percentage + '%' }"
                    ></div>
                    <span class="option-percentage">{{ opt.percentage }}%</span>
                  </div>
                </div>
              </div>
              <a-divider />
            </div>
            <a-empty v-if="selectQuestions.length === 0" description="暂无选择题数据" />
          </a-tab-pane>

          <a-tab-pane key="fill" tab="填空题统计">
            <div v-for="q in fillQuestions" :key="q.id" class="fill-question-stat">
              <div class="question-header">
                <h4 class="question-title">{{ q.title }}</h4>
                <div class="question-meta">
                  <a-tag color="green">填空题</a-tag>
                  <span class="meta-text">共 {{ q.total_answers }} 人回答</span>
                </div>
              </div>
              
              <div v-if="q.keywords.length > 0" class="keywords-section">
                <h5 class="section-title">关键词统计</h5>
                <div class="keywords-cloud">
                  <a-tag 
                    v-for="(kw, idx) in q.keywords" 
                    :key="idx"
                    :color="getKeywordColor(idx)"
                    :style="{ fontSize: getKeywordSize(kw.count, q.keywords[0].count) + 'px' }"
                  >
                    {{ kw.word }} ({{ kw.count }})
                  </a-tag>
                </div>
              </div>

              <div v-if="q.recent_answers.length > 0" class="answers-section">
                <h5 class="section-title">最近回答</h5>
                <a-list :dataSource="q.recent_answers">
                  <a-list-item slot="renderItem" slot-scope="item">
                    <a-list-item-meta>
                      <template slot="title">
                        <a-icon type="user" />
                        <span class="answer-author">{{ item.author }}</span>
                        <span class="answer-time">{{ item.created_at }}</span>
                      </template>
                      <template slot="description">
                        {{ item.answer }}
                      </template>
                    </a-list-item-meta>
                  </a-list-item>
                </a-list>
              </div>
              
              <a-divider />
            </div>
            <a-empty v-if="fillQuestions.length === 0" description="暂无填空题数据" />
          </a-tab-pane>
        </a-tabs>
        <a-empty v-else description="暂无统计数据" />
      </a-card>
    </div>
  </a-spin>
</div>
</template>

<script>
import axios from 'axios'

export default {
  data: function () {
    return {
      loading: true,
      paper: {},
      summary: null,
      selectQuestions: [],
      fillQuestions: [],
      submissionTrend: []
    }
  },
  created: function () {
    const paperId = this.$route.params.paperId || this.$route.query.paperId
    if (paperId) {
      this.loadStatistics(paperId)
    }
  },
  methods: {
    loadStatistics: function (paperId) {
      this.loading = true
      axios
        .post(`/paper/dashboard/paper/${paperId}/`, {})
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.paper = resp.paper
            this.summary = resp.summary
            this.selectQuestions = resp.select_questions || []
            this.fillQuestions = resp.fill_questions || []
            this.submissionTrend = resp.submission_trend || []
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.loading = false
        })
    },
    goBack: function () {
      this.$router.push('/guide/dashboard')
    },
    getTrendHeight: function (count) {
      const maxCount = Math.max(...this.submissionTrend.map(t => t.count), 1)
      return (count / maxCount * 100) || 0
    },
    getKeywordColor: function (idx) {
      const colors = ['blue', 'green', 'purple', 'cyan', 'orange', 'gold', 'geekblue', 'lime']
      return colors[idx % colors.length]
    },
    getKeywordSize: function (count, maxCount) {
      const baseSize = 12
      const maxSize = 20
      const ratio = count / Math.max(maxCount, 1)
      return Math.round(baseSize + ratio * (maxSize - baseSize))
    }
  }
}
</script>

<style scoped>
.paper-stats-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
}

.page-title {
  margin: 8px 0 0 0;
  font-size: 24px;
  color: #1890ff;
}

.summary-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.summary-card {
  border-radius: 8px;
}

.summary-item {
  text-align: center;
}

.summary-label {
  display: block;
  font-size: 14px;
  color: #666;
}

.summary-value {
  display: block;
  font-size: 32px;
  font-weight: bold;
  color: #1890ff;
  margin-top: 8px;
}

.summary-value.danger {
  color: #f5222d;
}

.trend-section {
  margin-bottom: 20px;
}

.trend-bars {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  height: 200px;
  padding: 20px 0;
}

.trend-day {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
}

.trend-bar {
  flex: 1;
  width: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.trend-bar-fill {
  width: 40px;
  background: linear-gradient(180deg, #1890ff, #91d5ff);
  border-radius: 4px 4px 0 0;
  position: relative;
  min-height: 4px;
  transition: height 0.5s;
}

.trend-count {
  position: absolute;
  top: -24px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  color: #1890ff;
  font-weight: bold;
}

.trend-date {
  font-size: 12px;
  color: #666;
  margin-top: 8px;
}

.questions-section {
  margin-top: 20px;
}

.question-stat {
  margin-bottom: 16px;
}

.question-header {
  margin-bottom: 16px;
}

.question-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #333;
}

.question-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.meta-text {
  font-size: 14px;
  color: #666;
}

.meta-text.rating {
  color: #722ed1;
}

.options-list {
  padding-left: 16px;
}

.option-item {
  margin-bottom: 12px;
}

.option-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.option-text {
  font-size: 14px;
  color: #333;
}

.option-count {
  font-size: 12px;
  color: #666;
}

.option-bar {
  display: flex;
  align-items: center;
  gap: 8px;
}

.option-bar {
  height: 24px;
  background: #f0f0f0;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}

.option-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #1890ff, #36cfc9);
  border-radius: 12px;
  transition: width 0.5s;
}

.option-percentage {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 12px;
  color: #666;
}

.fill-question-stat {
  margin-bottom: 16px;
}

.section-title {
  margin: 16px 0 12px 0;
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.keywords-section {
  margin-bottom: 16px;
}

.keywords-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.answers-section {
  margin-top: 16px;
}

.answer-author {
  color: #1890ff;
  margin-right: 12px;
}

.answer-time {
  color: #999;
  font-size: 12px;
}
</style>
