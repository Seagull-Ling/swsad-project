<template>
<div class="recommendations-container">
  <div class="page-header">
    <h2 class="page-title">智能问卷推荐</h2>
    <p class="page-desc">根据您的历史行为，为您推荐合适的问卷和模板</p>
  </div>

  <a-spin :spinning="loading">
    <div v-if="userPreferences" class="preferences-section">
      <a-card title="您的偏好分析" :bordered="false">
        <div class="preference-tags">
          <span v-if="userPreferences.top_categories.length > 0" class="preference-label">
            偏好分类：
            <a-tag v-for="cat in userPreferences.top_categories" :key="cat" color="blue">
              {{ getCategoryName(cat) }}
            </a-tag>
          </span>
          <span v-if="userPreferences.top_tags.length > 0" class="preference-label">
            偏好标签：
            <a-tag v-for="tag in userPreferences.top_tags" :key="tag" color="green">
              {{ tag }}
            </a-tag>
          </span>
        </div>
      </a-card>
    </div>

    <div class="recommendations-section">
      <a-tabs v-model="activeTab">
        <a-tab-pane key="templates" tab="推荐模板">
          <div v-if="templates.length > 0" class="template-grid">
            <a-card
              v-for="item in templates"
              :key="'tpl_' + item.id"
              hoverable
              class="recommend-card"
            >
              <div slot="title" class="card-title">
                <a-icon type="file-text" />
                <span>{{ item.title }}</span>
                <a-tag color="purple" class="card-badge">模板</a-tag>
              </div>
              <p class="card-desc">{{ item.description || '暂无描述' }}</p>
              <div class="card-meta">
                <span class="meta-item">
                  <a-icon type="folder" />
                  {{ item.category_name }}
                </span>
                <span class="meta-item">
                  <a-icon type="fire" />
                  {{ item.usage_count }} 人使用
                </span>
                <span class="meta-item">
                  <a-icon type="question-circle" />
                  {{ item.questions_count }} 题
                </span>
              </div>
              <div v-if="item.tags" class="card-tags">
                <a-tag v-for="tag in item.tags.split(',')" :key="tag" color="cyan">
                  {{ tag.trim() }}
                </a-tag>
              </div>
              <div class="card-reason">
                <a-icon type="bulb" />
                <span>{{ item.reason }}</span>
              </div>
              <a-button type="primary" block @click="useTemplate(item)" class="use-btn">
                使用模板
              </a-button>
            </a-card>
          </div>
          <a-empty v-else description="暂无推荐模板" />
        </a-tab-pane>

        <a-tab-pane key="papers" tab="推荐问卷">
          <div v-if="papers.length > 0" class="paper-list">
            <a-card
              v-for="item in papers"
              :key="'paper_' + item.id"
              hoverable
              class="recommend-card"
              @click="openPaper(item)"
            >
              <div slot="title" class="card-title">
                <a-icon type="form" />
                <span>{{ item.title }}</span>
                <a-tag color="orange" class="card-badge">问卷</a-tag>
              </div>
              <p class="card-desc">{{ item.description || '暂无描述' }}</p>
              <div class="card-meta">
                <span class="meta-item">
                  <a-icon type="folder" />
                  {{ item.category_name }}
                </span>
                <span class="meta-item">
                  <a-icon type="user" />
                  创建者：{{ item.creater }}
                </span>
                <span class="meta-item">
                  <a-icon type="team" />
                  {{ item.total_responses }} 人填写
                </span>
              </div>
              <div v-if="item.tags" class="card-tags">
                <a-tag v-for="tag in item.tags.split(',')" :key="tag" color="cyan">
                  {{ tag.trim() }}
                </a-tag>
              </div>
              <div class="card-reason">
                <a-icon type="bulb" />
                <span>{{ item.reason }}</span>
              </div>
            </a-card>
          </div>
          <a-empty v-else description="暂无推荐问卷" />
        </a-tab-pane>
      </a-tabs>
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
      activeTab: 'templates',
      userPreferences: null,
      templates: [],
      papers: []
    }
  },
  created: function () {
    this.loadRecommendations()
  },
  methods: {
    getCategoryName: function (code) {
      const categories = {
        'survey': '调查问卷',
        'feedback': '反馈问卷',
        'test': '测试问卷',
        'vote': '投票问卷',
        'other': '其他'
      }
      return categories[code] || code
    },
    loadRecommendations: function () {
      this.loading = true
      axios
        .post('/paper/recommendations/', {})
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.userPreferences = resp.user_preferences
            this.templates = resp.recommendations.filter(r => r.type === 'template')
            this.papers = resp.recommendations.filter(r => r.type === 'paper')
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.loading = false
        })
    },
    useTemplate: function (template) {
      this.$message.info(`使用模板: ${template.title}`)
    },
    openPaper: function (paper) {
      this.$router.push({
        name: 'fillQn',
        params: {
          qn: {
            id: paper.id,
            title: paper.title
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.recommendations-container {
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

.preferences-section {
  margin-bottom: 20px;
}

.preference-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.preference-label {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.recommendations-section {
  margin-top: 20px;
}

.template-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.paper-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.recommend-card {
  cursor: pointer;
  transition: transform 0.3s;
}

.recommend-card:hover {
  transform: translateY(-4px);
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.card-badge {
  margin-left: auto;
}

.card-desc {
  color: #666;
  margin: 8px 0;
  height: 40px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin: 12px 0;
  font-size: 12px;
  color: #999;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.card-tags {
  margin: 12px 0;
}

.card-tags .ant-tag {
  margin: 4px 4px 4px 0;
}

.card-reason {
  background: #f0f5ff;
  padding: 8px 12px;
  border-radius: 4px;
  margin: 12px 0;
  font-size: 12px;
  color: #1890ff;
  display: flex;
  align-items: flex-start;
  gap: 6px;
}

.use-btn {
  margin-top: 12px;
}
</style>
