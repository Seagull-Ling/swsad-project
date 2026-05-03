<template>
<div class="data-cleaning-container">
  <div class="page-header">
    <h2 class="page-title">数据清洗与预处理</h2>
    <p class="page-desc">重复提交检测、异常数据管理</p>
  </div>

  <a-spin :spinning="loading">
    <a-tabs v-model="activeTab">
      <a-tab-pane key="detect" tab="重复检测">
        <a-card title="检测配置" :bordered="false">
          <a-form layout="inline">
            <a-form-item label="检测范围">
              <a-select 
                v-model="detectForm.scope" 
                style="width: 160px"
              >
                <a-select-option value="all">全部问卷</a-select-option>
                <a-select-option value="single">指定问卷</a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="选择问卷" v-if="detectForm.scope === 'single'">
              <a-select 
                v-model="detectForm.paperId" 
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
            <a-form-item label="时间窗口(分钟)">
              <a-input-number 
                v-model="detectForm.timeWindow" 
                :min="1" 
                :max="60"
              />
            </a-form-item>
            <a-form-item>
              <a-button type="primary" @click="runDetect" :loading="detecting">
                开始检测
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>

        <a-card title="检测结果" :bordered="false" style="margin-top: 20px" v-if="detectResult">
          <div class="detect-summary">
            <a-statistic title="检测到的重复组" :value="detectResult.summary.total_duplicate_groups" />
            <a-statistic title="重复提交数" :value="detectResult.summary.total_duplicate_submissions" />
            <a-statistic title="检测时间窗口" :value="detectResult.summary.time_window_minutes" suffix="分钟" />
          </div>

          <a-table 
            :columns="duplicateColumns" 
            :dataSource="detectResult.duplicate_groups" 
            rowKey="paper_id"
            :pagination="{ pageSize: 10 }"
          >
            <template slot="submissions" slot-scope="text, record">
              <div v-for="(sub, idx) in record.submissions" :key="idx" class="submission-item">
                <span class="sub-time">{{ sub.submitted_at }}</span>
                <span class="sub-ip" v-if="sub.ip_address">IP: {{ sub.ip_address }}</span>
                <a-popconfirm
                  title="确定删除此提交记录吗？"
                  @confirm="removeDuplicate(sub.id)"
                  okText="确定"
                  cancelText="取消"
                >
                  <a-button type="link" size="small" icon="delete">删除</a-button>
                </a-popconfirm>
              </div>
            </template>
          </a-table>
        </a-card>
      </a-tab-pane>

      <a-tab-pane key="flagged" tab="异常数据">
        <a-card title="筛选条件" :bordered="false">
          <a-form layout="inline">
            <a-form-item label="选择问卷">
              <a-select 
                v-model="flaggedForm.paperId" 
                style="width: 240px"
                placeholder="全部问卷"
                allowClear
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
            <a-form-item>
              <a-button type="primary" @click="loadFlagged" :loading="loadingFlagged">
                查询
              </a-button>
            </a-form-item>
          </a-form>
        </a-card>

        <a-card title="异常提交记录" :bordered="false" style="margin-top: 20px">
          <div class="flagged-summary" v-if="flaggedData">
            <a-alert 
              :message="`共发现 ${flaggedData.total_flagged} 条异常提交记录`" 
              type="warning"
              showIcon
              style="margin-bottom: 16px"
            />
          </div>

          <a-table 
            :columns="flaggedColumns" 
            :dataSource="flaggedData.flagged_submissions || []" 
            rowKey="id"
            :loading="loadingFlagged"
            :pagination="{ pageSize: 10 }"
          >
            <template slot="status" slot-scope="text">
              <a-tag color="red">重复提交</a-tag>
            </template>
            <template slot="action" slot-scope="text, record">
              <a-popconfirm
                title="确定删除此提交记录吗？"
                @confirm="removeDuplicate(record.id)"
                okText="确定"
                cancelText="取消"
              >
                <a-button type="link" size="small" icon="delete">删除</a-button>
              </a-popconfirm>
            </template>
          </a-table>
        </a-card>
      </a-tab-pane>

      <a-tab-pane key="rules" tab="清洗规则">
        <a-card title="数据清洗规则说明" :bordered="false">
          <a-timeline>
            <a-timeline-item color="blue">
              <p class="timeline-title">重复提交检测</p>
              <p class="timeline-content">
                系统自动检测同一用户在短时间内（可配置时间窗口）对同一问卷的多次提交。
              </p>
            </a-timeline-item>
            <a-timeline-item color="green">
              <p class="timeline-title">IP地址追踪</p>
              <p class="timeline-content">
                记录每次提交的IP地址，用于识别可能的恶意刷票行为。
              </p>
            </a-timeline-item>
            <a-timeline-item color="orange">
              <p class="timeline-title">异常标记</p>
              <p class="timeline-content">
                检测到的重复提交会被自动标记为异常数据，便于管理员审核和处理。
              </p>
            </a-timeline-item>
            <a-timeline-item color="red">
              <p class="timeline-title">数据清理</p>
              <p class="timeline-content">
                管理员或问卷创建者可以删除确认的重复提交记录，确保统计数据的准确性。
              </p>
            </a-timeline-item>
          </a-timeline>
        </a-card>

        <a-card title="建议设置" :bordered="false" style="margin-top: 20px">
          <a-descriptions :column="1" bordered>
            <a-descriptions-item label="时间窗口建议">
              一般建议设置为 5-10 分钟。时间太短可能会漏掉一些真实的重复提交，时间太长可能会误判正常的多次提交。
            </a-descriptions-item>
            <a-descriptions-item label="管理员权限">
              管理员可以查看全站的异常数据，普通用户只能查看自己创建的问卷的异常数据。
            </a-descriptions-item>
            <a-descriptions-item label="删除操作">
              删除异常提交记录是不可逆操作，请在确认前仔细核对。建议先导出数据备份后再进行清理。
            </a-descriptions-item>
          </a-descriptions>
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
      detecting: false,
      loadingFlagged: false,
      activeTab: 'detect',
      myPapers: [],
      
      detectForm: {
        scope: 'all',
        paperId: null,
        timeWindow: 5
      },
      detectResult: null,
      
      flaggedForm: {
        paperId: null
      },
      flaggedData: null,
      
      duplicateColumns: [
        { title: '问卷名称', dataIndex: 'paper_title', key: 'paper_title' },
        { title: '用户', dataIndex: 'user', key: 'user' },
        { title: '时间差(分钟)', dataIndex: 'time_diff_minutes', key: 'time_diff_minutes' },
        { title: '提交记录', dataIndex: 'submissions', key: 'submissions', scopedSlots: { customRender: 'submissions' } }
      ],
      
      flaggedColumns: [
        { title: 'ID', dataIndex: 'id', key: 'id' },
        { title: '问卷名称', dataIndex: 'paper_title', key: 'paper_title' },
        { title: '用户', dataIndex: 'user', key: 'user' },
        { title: '提交时间', dataIndex: 'submitted_at', key: 'submitted_at' },
        { title: 'IP地址', dataIndex: 'ip_address', key: 'ip_address' },
        { title: '状态', dataIndex: 'is_duplicate', key: 'is_duplicate', scopedSlots: { customRender: 'status' } },
        { title: '操作', key: 'action', scopedSlots: { customRender: 'action' } }
      ]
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
    runDetect: function () {
      this.detecting = true
      const params = {
        time_window: this.detectForm.timeWindow
      }
      if (this.detectForm.scope === 'single' && this.detectForm.paperId) {
        params.paper_id = this.detectForm.paperId
      }
      
      axios
        .post('/paper/cleaning/duplicates/', params)
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.detectResult = resp
            this.$message.success('检测完成')
          } else {
            this.$message.error(resp.message)
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.detecting = false
        })
    },
    loadFlagged: function () {
      this.loadingFlagged = true
      const params = {}
      if (this.flaggedForm.paperId) {
        params.paper_id = this.flaggedForm.paperId
      }
      
      axios
        .post('/paper/cleaning/flagged/', params)
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.flaggedData = resp
          } else {
            this.$message.error(resp.message)
          }
        })
        .catch((error) => this.$message.error(error))
        .finally(() => {
          this.loadingFlagged = false
        })
    },
    removeDuplicate: function (submissionId) {
      axios
        .post('/paper/cleaning/remove_duplicate/', {
          submission_id: submissionId
        })
        .then((response) => {
          var resp = response.data
          if (resp.code === 0) {
            this.$message.success('删除成功')
            if (this.activeTab === 'detect' && this.detectResult) {
              this.runDetect()
            }
            if (this.activeTab === 'flagged') {
              this.loadFlagged()
            }
          } else {
            this.$message.error(resp.message)
          }
        })
        .catch((error) => this.$message.error(error))
    }
  }
}
</script>

<style scoped>
.data-cleaning-container {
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

.detect-summary {
  display: flex;
  gap: 48px;
  margin-bottom: 24px;
}

.submission-item {
  padding: 8px 0;
  border-bottom: 1px dashed #e8e8e8;
  display: flex;
  align-items: center;
  gap: 16px;
}

.submission-item:last-child {
  border-bottom: none;
}

.sub-time {
  color: #333;
  font-family: monospace;
}

.sub-ip {
  color: #666;
  font-size: 12px;
}

.flagged-summary {
  margin-bottom: 16px;
}

.timeline-title {
  font-weight: bold;
  margin: 0;
}

.timeline-content {
  margin: 4px 0 0 0;
  color: #666;
}
</style>
