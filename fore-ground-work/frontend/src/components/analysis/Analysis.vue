<template>
<div class="analysis-container">
  <div class="page-header">
    <h2 class="page-title">高级统计分析</h2>
    <p class="page-desc">交叉分析、趋势分析、相关性分析</p>
  </div>

  <a-spin :spinning="loading">
    <a-tabs v-model="activeTab">
      <a-tab-pane key="cross" tab="交叉分析">
        <a-card title="交叉分析配置" :bordered="false">
          <a-form layout="inline">
            <a-form-item label="选择问卷">
              <a-select 
                v-model="crossForm.paperId" 
                style="width: 240px"
                placeholder="请选择问卷"
                @change="loadPaperQuestions"
              >
                <a-select-option 
                  v-for="p in myPapers" 
                  :key="p.id" 
                  :value="p.id"
                >
                  {{ p.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="题目1">
              <a-select 
                v-model="crossForm.question1Id" 
                style="width: 200px"
                placeholder="请选择题目"
              >
                <a-select-option 
                  v-for="q in selectQuestions" 
                  :key="q.id" 
                  :value="q.id"
                >
                  {{ q.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="题目2">
              <a-select 
                v-model="crossForm.question2Id" 
                style="width: 200px"
                placeholder="请选择题目"
              >
                <a-select-option 
                  v-for="q in selectQuestions" 
                  :key="q.id" 
                  :value="q.id"
                >
                  {{ q.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item>
              <a-button type="primary" @click="runCrossAnalysis" :loading="analyzing">
                开始分析
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>

        <a-card title="交叉分析结果" :bordered="false" style="margin-top: 20px" v-if="crossResult">
          <div class="analysis-result">
            <div class="result-info">
              <p><strong>题目1：</strong>{{ crossResult.question1.title }}</p>
              <p><strong>题目2：</strong>{{ crossResult.question2.title }}</p>
              <p><strong>共同回答者：</strong>{{ crossResult.common_respondents }} 人</p>
            </div>
            
            <a-table 
              :columns="crossColumns" 
              :dataSource="crossTableData" 
              :pagination="false"
              bordered
              size="small"
            >
              <template slot="option1" slot-scope="text">
                <strong>{{ text }}</strong>
              </template>
            </a-table>
          </div>
        </a-card>
      </a-tab-pane>

      <a-tab-pane key="trend" tab="趋势分析">
        <a-card title="趋势分析配置" :bordered="false">
          <a-form layout="inline">
            <a-form-item label="分析范围">
              <a-select 
                v-model="trendForm.scope" 
                style="width: 160px"
              >
                <a-select-option value="all">全部问卷</a-select-option>
                <a-select-option value="single">指定问卷</a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="选择问卷" v-if="trendForm.scope === 'single'">
              <a-select 
                v-model="trendForm.paperId" 
                style="width: 240px"
                placeholder="请选择问卷"
              >
                <a-select-option 
                  v-for="p in myPapers" 
                  :key="p.id" 
                  :value="p.id"
                >
                  {{ p.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="分析天数">
              <a-input-number 
                v-model="trendForm.days" 
                :min="7" 
                :max="90"
              />
            </a-form-item>
            <a-form-item>
              <a-button type="primary" @click="runTrendAnalysis" :loading="analyzing">
                开始分析
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>

        <a-card title="趋势分析结果" :bordered="false" style="margin-top: 20px" v-if="trendResult">
          <div class="trend-summary">
            <a-statistic title="总提交数" :value="trendResult.summary.total" />
            <a-statistic title="日均提交" :value="trendResult.summary.average_per_day" :precision="2" />
            <a-statistic title="分析天数" :value="trendResult.summary.days_analyzed" />
          </div>
          
          <div class="trend-chart-simple">
            <div class="chart-bars">
              <div v-for="item in trendResult.trend_data" :key="item.date" class="chart-bar">
                <div class="bar-wrapper">
                  <div 
                    class="bar-fill" 
                    :style="{ height: getTrendChartHeight(item.count) + '%' }"
                  >
                    <span class="bar-value">{{ item.count }}</span>
                  </div>
                </div>
                <div class="bar-label">{{ item.date.split('-')[2] }}</div>
              </div>
            </div>
          </div>
        </a-card>
      </a-tab-pane>

      <a-tab-pane key="correlation" tab="相关性分析">
        <a-card title="相关性分析配置" :bordered="false">
          <p class="tips">相关性分析用于分析两个评分题或单选题之间的相关程度。</p>
          <a-form layout="inline">
            <a-form-item label="选择问卷">
              <a-select 
                v-model="corrForm.paperId" 
                style="width: 240px"
                placeholder="请选择问卷"
                @change="loadPaperQuestions"
              >
                <a-select-option 
                  v-for="p in myPapers" 
                  :key="p.id" 
                  :value="p.id"
                >
                  {{ p.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="题目1">
              <a-select 
                v-model="corrForm.question1Id" 
                style="width: 200px"
                placeholder="请选择题目"
              >
                <a-select-option 
                  v-for="q in ratingQuestions" 
                  :key="q.id" 
                  :value="q.id"
                >
                  {{ q.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="题目2">
              <a-select 
                v-model="corrForm.question2Id" 
                style="width: 200px"
                placeholder="请选择题目"
              >
                <a-select-option 
                  v-for="q in ratingQuestions" 
                  :key="q.id" 
                  :value="q.id"
                >
                  {{ q.title }}
                </a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item>
              <a-button type="primary" @click="runCorrelationAnalysis" :loading="analyzing">
                开始分析
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>

        <a-card title="相关性分析结果" :bordered="false" style="margin-top: 20px" v-if="corrResult">
          <div class="corr-result">
            <div class="corr-info">
              <p><strong>题目1：</strong>{{ corrResult.question1.title }}</p>
              <p><strong>题目2：</strong>{{ corrResult.question2.title }}</p>
            </div>
            
            <div class="corr-value">
              <div class="corr-label">相关系数 (Pearson)</div>
              <div class="corr-number" :class="getCorrClass(corrResult.correlation_coefficient)">
                {{ corrResult.correlation_coefficient }}
              </div>
              <div class="corr-interpretation">
                <a-alert 
                  :message="corrResult.interpretation" 
                  :type="getCorrAlertType(corrResult.correlation_coefficient)"
                  showIcon
                />
              </div>
            </div>

            <div class="corr-sample">
              <p><strong>样本数量：</strong>{{ corrResult.sample_size }}</p>
            </div>

            <div v-if="corrResult.data_points.length > 0" class="scatter-plot">
              <h4>散点图示意</h4>
              <div class="scatter-container">
                <div 
                  v-for="(point, idx) in corrResult.data_points.slice(0, 50)" 
                  :key="idx"
                  class="scatter-point"
                  :style="{ 
                    left: (point.x / maxX * 100) + '%', 
                    bottom: (point.y / maxY * 100) + '%' 
                  }"
                ></div>
              </div>
            </div>
          </div>
        </a-card>
      </a-tab-pane>
    </a-tabs>
  </a-spin>
</div>
</template>

<script>
import axios from 'axios'
import { mapState } from 'vuex'

export default {
  data: function () {
    return {
      loading: false,
      analyzing: false,
      activeTab: 'cross',
      myPapers: [],
      selectQuestions: [],
      ratingQuestions: [],
      
      crossForm: {
        paperId: null,
        question1Id: null,
        question2Id: null
      },
      crossResult: null,
      crossColumns: [],
      crossTableData: [],
      
      trendForm: {
        scope: 'all',
        paperId: null,
        days: 30
      },
      trendResult: null,
      
      corrForm: {
        paperId: null,
        question1Id: null,
        question2Id: null
      },
      corrResult: null,
      maxX: 0,
      maxY: 0
    }
  },
  computed: {
    ...mapState(['userInfo'])
  },
  created: function () {
    this.loadMyPapers()
  },
  methods: {
    loadMyPapers: function () {
      this.loading = true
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
    loadPaperQuestions: function (paperId) {
      const paper = this.myPapers.find(p => p.id === paperId)
      if (paper) {
        this.selectQuestions = paper.Question_select || []
        this.ratingQuestions = this.selectQuestions.filter(q => 
          q.question_type === 'rating' || q.question_type === 'single'
        )
      }
    },
    runCrossAnalysis: function () {
      if (!this.crossForm.paperId || !this.crossForm.question1Id || !this.crossForm.question2Id) {
        this.$message.warning('请选择问卷和两个题目')
        return
      }
      
      this.analyzing = true
      axios
        .post('/paper/analysis/cross/', {
          paper_id: this.crossForm.paperId,
          question1_id: this.crossForm.question1Id,
          question2_id: this.crossForm.question2Id
        })
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.crossResult = resp.result
            this.buildCrossTable()
          } else {
            this.$message.error(resp.message)
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.analyzing = false
        })
    },
    buildCrossTable: function () {
      if (!this.crossResult) return
      
      const q2Options = this.crossResult.question2.options
      
      this.crossColumns = [
        { title: this.crossResult.question1.title, dataIndex: 'option1', key: 'option1', scopedSlots: { customRender: 'option1' } }
      ]
      
      q2Options.forEach(opt => {
        this.crossColumns.push({
          title: opt.text,
          dataIndex: `opt_${opt.id}`,
          key: `opt_${opt.id}`
        })
      })
      
      this.crossColumns.push({
        title: '合计',
        dataIndex: 'total',
        key: 'total'
      })
      
      this.crossTableData = this.crossResult.cross_data.map(row => {
        const rowData = {
          key: row.option1_id,
          option1: row.option1_text
        }
        
        let rowTotal = 0
        row.values.forEach(val => {
          rowData[`opt_${val.option2_id}`] = `${val.count} (${val.percentage}%)`
          rowTotal += val.count
        })
        rowData.total = rowTotal
        
        return rowData
      })
    },
    runTrendAnalysis: function () {
      this.analyzing = true
      const params = {
        days: this.trendForm.days
      }
      if (this.trendForm.scope === 'single' && this.trendForm.paperId) {
        params.paper_id = this.trendForm.paperId
      }
      
      axios
        .post('/paper/analysis/trend/', params)
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.trendResult = resp
          } else {
            this.$message.error(resp.message)
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.analyzing = false
        })
    },
    getTrendChartHeight: function (count) {
      if (!this.trendResult || !this.trendResult.trend_data) return 0
      const maxCount = Math.max(...this.trendResult.trend_data.map(t => t.count), 1)
      return (count / maxCount * 100) || 0
    },
    runCorrelationAnalysis: function () {
      if (!this.corrForm.paperId || !this.corrForm.question1Id || !this.corrForm.question2Id) {
        this.$message.warning('请选择问卷和两个题目')
        return
      }
      
      this.analyzing = true
      axios
        .post('/paper/analysis/correlation/', {
          paper_id: this.corrForm.paperId,
          question1_id: this.corrForm.question1Id,
          question2_id: this.corrForm.question2Id
        })
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.corrResult = resp.result
            if (this.corrResult.data_points.length > 0) {
              this.maxX = Math.max(...this.corrResult.data_points.map(p => p.x), 1)
              this.maxY = Math.max(...this.corrResult.data_points.map(p => p.y), 1)
            }
          } else {
            this.$message.error(resp.message)
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.analyzing = false
        })
    },
    getCorrClass: function (r) {
      const absR = Math.abs(r)
      if (absR >= 0.7) return 'corr-strong'
      if (absR >= 0.4) return 'corr-medium'
      if (absR >= 0.2) return 'corr-weak'
      return 'corr-none'
    },
    getCorrAlertType: function (r) {
      const absR = Math.abs(r)
      if (absR >= 0.7) return 'success'
      if (absR >= 0.4) return 'info'
      if (absR >= 0.2) return 'warning'
      return 'info'
    }
  }
}
</script>

<style scoped>
.analysis-container {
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

.tips {
  color: #666;
  margin-bottom: 16px;
  padding: 8px 12px;
  background: #f0f5ff;
  border-radius: 4px;
}

.analysis-result {
  padding: 16px;
}

.result-info {
  margin-bottom: 20px;
}

.result-info p {
  margin: 8px 0;
}

.trend-summary {
  display: flex;
  gap: 48px;
  margin-bottom: 32px;
}

.trend-chart-simple {
  margin-top: 20px;
}

.chart-bars {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  height: 250px;
  padding: 40px 20px 20px;
  background: #fafafa;
  border-radius: 8px;
}

.chart-bar {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
}

.bar-wrapper {
  flex: 1;
  width: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.bar-fill {
  width: 24px;
  background: linear-gradient(180deg, #1890ff, #91d5ff);
  border-radius: 4px 4px 0 0;
  position: relative;
  min-height: 4px;
}

.bar-value {
  position: absolute;
  top: -24px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  color: #1890ff;
  font-weight: bold;
}

.bar-label {
  font-size: 12px;
  color: #666;
  margin-top: 8px;
}

.corr-result {
  padding: 16px;
}

.corr-info p {
  margin: 8px 0;
}

.corr-value {
  text-align: center;
  margin: 32px 0;
}

.corr-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 16px;
}

.corr-number {
  font-size: 48px;
  font-weight: bold;
  margin-bottom: 16px;
}

.corr-number.corr-strong {
  color: #52c41a;
}

.corr-number.corr-medium {
  color: #1890ff;
}

.corr-number.corr-weak {
  color: #faad14;
}

.corr-number.corr-none {
  color: #999;
}

.corr-interpretation {
  max-width: 400px;
  margin: 0 auto;
}

.corr-sample {
  margin-top: 24px;
}

.scatter-plot {
  margin-top: 24px;
}

.scatter-plot h4 {
  margin-bottom: 16px;
}

.scatter-container {
  position: relative;
  width: 100%;
  height: 200px;
  background: #fafafa;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
}

.scatter-point {
  position: absolute;
  width: 8px;
  height: 8px;
  background: #1890ff;
  border-radius: 50%;
  opacity: 0.6;
  transform: translate(-50%, 50%);
}
</style>
