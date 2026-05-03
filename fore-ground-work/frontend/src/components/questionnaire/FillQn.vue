<template>
<div>
  <div class="qn-title-container">
    <div class="qn-title-text">{{ qn.title }}</div>
    <div class="qn-title-hint">{{ hint }}</div>
  </div>
  <div class="qn-container">
    <div class="progress-header">
      <div class="progress-info">
        <span>填写进度</span>
        <span>{{ completedCount }}/{{ qn.q.length }} 题已完成</span>
      </div>
      <a-progress class="progress-container" :percent="progressPercent" :showInfo="false" />
    </div>
    
    <div class="settings-section" v-if="!showSettings">
      <a-switch 
        v-model="autoFillEnabled" 
        checked-children="自动填充开" 
        un-checked-children="自动填充关"
        @change="onAutoFillChange"
      />
      <span class="settings-hint">开启后将根据您的历史回答自动填充答案</span>
    </div>
    
    <div class="questions-wrapper">
      <div 
        class="qn-cell" 
        v-for="(q, i) in qn.q" 
        :key="i"
        :class="{ 
          'qn-cell-error': hasError(q, i),
          'qn-cell-warning': hasWarning(q, i)
        }"
      >
        <div class="qn-header">
          <span class="qn-number">{{ i + 1 }}.</span>
          <span class="qn-title">{{ q.name }}</span>
          <a-tag v-if="q.required" color="red">必填</a-tag>
          <a-tag v-else color="default">选填</a-tag>
        </div>
        
        <div class="qn-warning" v-if="hasWarning(q, i)">
          <a-icon type="exclamation-circle" class="warning-icon" />
          {{ getWarningMessage(q) }}
        </div>
        
        <div class="qn-error" v-if="showErrors && hasError(q, i)">
          <a-icon type="close-circle" class="error-icon" />
          {{ getErrorMessage(q) }}
        </div>
        
        <div v-if="q.type == 'single'" class="qn-choices">
          <a-radio-group v-model="q.answer" @change="onAnswerChange(q, i)">
            <a-radio 
              class="qn-choice" 
              v-for="j in q.cnum" 
              :key="j" 
              :value="q.choices[j-1].id"
            >
              {{ q.choices[j-1].text }}
            </a-radio>
          </a-radio-group>
        </div>
        
        <div v-else-if="q.type == 'multi'" class="qn-choices">
          <a-checkbox-group v-model="q.answer" @change="onAnswerChange(q, i)">
            <a-checkbox 
              class="qn-choice" 
              v-for="j in q.cnum" 
              :key="j" 
              :value="q.choices[j-1].id"
            >
              {{ q.choices[j-1].text }}
            </a-checkbox>
          </a-checkbox-group>
        </div>
        
        <div v-else-if="q.type == 'text'">
          <a-textarea 
            class="qn-textarea" 
            v-model="q.answer"
            :placeholder="q.placeholder || '请输入您的答案'"
            :rows="3"
            @blur="onTextAnswerBlur(q, i)"
            @input="onAnswerChange(q, i)"
          />
          <div class="char-count" v-if="q.answer">
            已输入 {{ q.answer.length }} 个字符
          </div>
        </div>
        
        <div class="auto-fill-hint" v-if="q.hasHistoryAnswer && autoFillEnabled">
          <a-icon type="info-circle" class="hint-icon" />
          根据您的历史回答自动填充
          <a-button type="link" size="small" @click="clearAutoFill(q, i)">
            清除
          </a-button>
        </div>
      </div>
    </div>
    
    <div class="action-buttons">
      <a-button @click="saveDraft">
        <a-icon type="save" /> 保存草稿
      </a-button>
      <a-button type="primary" class="submit-btn" @click="fillQn">
        <a-icon type="check" /> 提交问卷
      </a-button>
    </div>
    
    <a-modal 
      title="草稿已保存" 
      v-model="draftSavedModal"
      :footer="null"
    >
      <div class="draft-saved-content">
        <a-icon type="check-circle" class="success-icon" />
        <p>您的回答已自动保存为草稿</p>
        <p class="draft-hint">下次填写时可以继续上次的进度</p>
      </div>
    </a-modal>
  </div>
</div>
</template>

<script>
import axios from 'axios'

export default {
  data: function () {
    return {
      qn: {
        title: '最喜欢的乐队调查',
        id: null,
        q: []
      },
      hint: '为了给您提供更好的服务，希望您能抽出几分钟时间，将您的感受和建议告诉我们，我们非常重视每位用户的宝贵意见，期待您的参与！现在我们就马上开始吧！',
      autoFillEnabled: true,
      showSettings: false,
      showErrors: false,
      draftSavedModal: false,
      autoSaveTimer: null,
      lastSaveTime: null
    }
  },
  computed: {
    progressPercent: function () {
      var totalNum = this.qn.q.length
      var answerNum = 0
      for (var i = 0; i < totalNum; i++) {
        if (this.isAnswerFilled(this.qn.q[i])) {
          answerNum++
        }
      }
      return parseInt(answerNum / totalNum * 100)
    },
    completedCount: function () {
      var count = 0
      for (var i = 0; i < this.qn.q.length; i++) {
        if (this.isAnswerFilled(this.qn.q[i])) {
          count++
        }
      }
      return count
    }
  },
  created: function () {
    var tQn = this.$route.params.qn
    this.qn.title = tQn.title
    this.qn.id = tQn.id
    
    var tQ
    var questionTitles = []
    
    for (let i = 0; i < tQn.Question_select.length; i++) {
      tQ = tQn.Question_select[i]
      var q = {
        type: tQ.mytype === '单选' ? 'single' : 'multi',
        name: tQ.title,
        id: tQ.id,
        cnum: tQ.option_num,
        choices: [],
        answer: null,
        required: tQ.required !== false,
        hasHistoryAnswer: false
      }
      for (let j = 0; j < tQ.option.length; j++) {
        q.choices.push({
          text: tQ.option[j].text,
          id: tQ.option[j].id
        })
      }
      this.qn.q.push(q)
      questionTitles.push(tQ.title)
    }
    
    for (let i = 0; i < tQn.Question_fill.length; i++) {
      tQ = tQn.Question_fill[i]
      this.qn.q.push({
        type: 'text',
        name: tQ.title,
        id: tQ.id,
        answer: null,
        required: tQ.required !== false,
        hasHistoryAnswer: false
      })
      questionTitles.push(tQ.title)
    }
    
    this.loadDraft()
    
    if (this.autoFillEnabled && questionTitles.length > 0) {
      this.loadHistoryAnswers(questionTitles)
    }
  },
  beforeDestroy: function () {
    if (this.autoSaveTimer) {
      clearTimeout(this.autoSaveTimer)
    }
  },
  methods: {
    isAnswerFilled: function (q) {
      if (q.type === 'text') {
        return q.answer != null && q.answer !== ''
      } else if (q.type === 'single') {
        return q.answer != null
      } else if (q.type === 'multi') {
        return q.answer != null && q.answer.length > 0
      }
      return false
    },
    hasError: function (q, index) {
      if (!q.required) return false
      return !this.isAnswerFilled(q)
    },
    hasWarning: function (q, index) {
      if (!this.isAnswerFilled(q)) return false
      
      if (q.type === 'text') {
        const answer = q.answer || ''
        if (answer.length < 2) {
          return true
        }
        if (/^[0-9]*$/.test(answer) && answer.length > 6) {
          return true
        }
        if (answer.length > 500) {
          return true
        }
      }
      
      if (q.type === 'multi') {
        if (q.answer && q.answer.length === q.cnum) {
          return true
        }
      }
      
      return false
    },
    getErrorMessage: function (q) {
      if (q.required && !this.isAnswerFilled(q)) {
        return '此题为必填项，请填写答案'
      }
      return ''
    },
    getWarningMessage: function (q) {
      if (q.type === 'text') {
        const answer = q.answer || ''
        if (answer.length < 2) {
          return '您填写的内容太短了，建议补充更多信息'
        }
        if (/^[0-9]*$/.test(answer) && answer.length > 6) {
          return '您填写的内容看起来像是一串数字，确认这是您想表达的吗？'
        }
        if (answer.length > 500) {
          return '您填写的内容较长，建议适当精简（最多500字符）'
        }
      }
      
      if (q.type === 'multi') {
        if (q.answer && q.answer.length === q.cnum) {
          return '您选择了所有选项，这可能意味着答案不够明确'
        }
      }
      
      return ''
    },
    onAnswerChange: function (q, index) {
      if (this.autoSaveTimer) {
        clearTimeout(this.autoSaveTimer)
      }
      
      this.autoSaveTimer = setTimeout(() => {
        this.autoSaveDraft()
      }, 3000)
    },
    onTextAnswerBlur: function (q, index) {
      this.onAnswerChange(q, index)
    },
    autoSaveDraft: function () {
      const questionsData = this.qn.q.map(q => ({
        type: q.type,
        id: q.id,
        answer: q.answer
      }))
      
      axios.post('/paper/save_draft/', {
        paper_id: this.qn.id,
        title: this.qn.title + ' - 填写草稿',
        questions: questionsData
      }).then(response => {
        const resp = response.data
        if (resp.code === 3) {
          this.lastSaveTime = new Date()
        }
      }).catch(error => {
        console.error('自动保存失败:', error)
      })
    },
    saveDraft: function () {
      const questionsData = this.qn.q.map(q => ({
        type: q.type,
        id: q.id,
        answer: q.answer
      }))
      
      axios.post('/paper/save_draft/', {
        paper_id: this.qn.id,
        title: this.qn.title + ' - 填写草稿',
        questions: questionsData
      }).then(response => {
        const resp = response.data
        if (resp.code === 3) {
          this.draftSavedModal = true
        } else {
          this.$message.error('保存草稿失败')
        }
      }).catch(error => {
        console.error(error)
        this.$message.error('保存草稿失败')
      })
    },
    loadDraft: function () {
      axios.post('/paper/get_draft/', {
        paper_id: this.qn.id
      }).then(response => {
        const resp = response.data
        if (resp.code === 3 && resp.draft) {
          const savedQuestions = resp.draft.questions || []
          
          savedQuestions.forEach(savedQ => {
            const targetQ = this.qn.q.find(q => q.id === savedQ.id)
            if (targetQ && savedQ.answer != null) {
              targetQ.answer = savedQ.answer
            }
          })
          
          this.$message.info('已恢复上次填写的草稿')
        }
      }).catch(error => {
        console.error('加载草稿失败:', error)
      })
    },
    loadHistoryAnswers: function (questionTitles) {
      axios.post('/paper/get_answer_history/', {
        question_titles: questionTitles
      }).then(response => {
        const resp = response.data
        if (resp.code === 3 && resp.history) {
          const history = resp.history
          
          this.qn.q.forEach(q => {
            if (history[q.name]) {
              const qHistory = history[q.name]
              
              if (q.type === 'single') {
                const matchedChoice = q.choices.find(c => c.text === qHistory.most_common)
                if (matchedChoice) {
                  q.answer = matchedChoice.id
                  q.hasHistoryAnswer = true
                }
              } else if (q.type === 'text' && qHistory.latest) {
                q.answer = qHistory.latest
                q.hasHistoryAnswer = true
              }
            }
          })
        }
      }).catch(error => {
        console.error('加载历史答案失败:', error)
      })
    },
    onAutoFillChange: function (checked) {
      if (checked) {
        const questionTitles = this.qn.q.map(q => q.name)
        this.loadHistoryAnswers(questionTitles)
      }
    },
    clearAutoFill: function (q, index) {
      q.answer = q.type === 'multi' ? [] : null
      q.hasHistoryAnswer = false
    },
    fillQn: function () {
      this.showErrors = false
      
      let hasInvalid = false
      let firstInvalidIndex = -1
      
      for (let i = 0; i < this.qn.q.length; i++) {
        const q = this.qn.q[i]
        if (q.required && !this.isAnswerFilled(q)) {
          hasInvalid = true
          if (firstInvalidIndex === -1) {
            firstInvalidIndex = i
          }
        }
      }
      
      if (hasInvalid) {
        this.showErrors = true
        this.$message.warning('请填写所有必填项')
        
        const invalidElements = document.querySelectorAll('.qn-cell-error')
        if (invalidElements.length > 0) {
          invalidElements[0].scrollIntoView({ behavior: 'smooth', block: 'center' })
        }
        return
      }
      
      var tSelectA = []
      var tFillA = []
      
      for (let i = 0; i < this.qn.q.length; i++) {
        let que = this.qn.q[i]
        let tque = {}
        
        if (que.type !== 'text') {
          tque = {
            id: que.id,
            option: []
          }
          for (let j = 0; j < que.choices.length; j++) {
            let op = que.choices[j]
            let top = {
              id: op.id,
              select: false
            }
            if (que.type === 'single') {
              if (que.answer === op.id) {
                top.select = true
              }
            } else {
              if (que.answer && que.answer.includes(op.id)) {
                top.select = true
              }
            }
            tque.option.push(top)
          }
          tSelectA.push(tque)
        } else {
          tque = {
            id: que.id,
            answer: que.answer
          }
          tFillA.push(tque)
        }
      }
      
      axios
        .post('/paper/fill/', {
          id: this.qn.id,
          Question_select: tSelectA,
          Question_fill: tFillA
        })
        .then((response) => {
          var resp = response.data
          if (resp.code === 2) {
            this.$message.error(resp.message)
          }
          if (resp.code === 3) {
            this.$message.success('填写问卷成功')
            this.$router.push({ path: '/guide/allQnList' })
          }
        })
        .catch((error) => this.$message.error(error))
    }
  }
}
</script>

<style scoped>
.qn-title-container {
  margin-left: calc(50vw - 300px);
  margin-top: 20px;
  width: 600px;
  text-align: center;
}

.qn-title-text {
  margin-top: 40px;
  font-size: 30px;
  font-weight: bolder;
}

.qn-title-hint {
  margin-top: 20px;
  font-size: 16px;
  color: #666;
}

.qn-container {
  margin-left: calc(50vw - 300px);
  margin-top: 40px;
  margin-bottom: 20px;
  width: 600px;
  text-align: center;
  padding: 20px 30px 30px 30px;
  background-color: white;
  border-radius: 3px;
  box-shadow: -1px 1px 5px var(--grey-shadow);
}

.progress-header {
  margin-bottom: 20px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
  color: #666;
}

.progress-container {
  margin-bottom: 10px;
}

.settings-section {
  display: flex;
  align-items: center;
  padding: 12px 15px;
  background-color: #f6ffed;
  border-radius: 4px;
  margin-bottom: 20px;
}

.settings-hint {
  margin-left: 10px;
  font-size: 13px;
  color: #52c41a;
}

.questions-wrapper {
  text-align: left;
}

.qn-cell {
  margin-top: 30px;
  padding: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 4px;
  transition: all 0.3s;
}

.qn-header {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.qn-number {
  font-size: 16px;
  font-weight: bold;
  margin-right: 5px;
}

.qn-title {
  font-size: 16px;
  font-weight: bold;
  margin-right: 10px;
}

.qn-warning {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  background-color: #fffbe6;
  border-radius: 4px;
  margin-bottom: 15px;
  font-size: 13px;
  color: #faad14;
}

.warning-icon {
  margin-right: 6px;
  font-size: 14px;
}

.qn-error {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  background-color: #fff2f0;
  border-radius: 4px;
  margin-bottom: 15px;
  font-size: 13px;
  color: #ff4d4f;
}

.error-icon {
  margin-right: 6px;
  font-size: 14px;
}

.qn-cell-error {
  border-color: #ff4d4f;
  background-color: #fff2f0;
}

.qn-cell-warning {
  border-color: #faad14;
}

.qn-choices {
  margin-top: 5px;
}

.qn-choice {
  display: block;
  margin-top: 12px;
  margin-left: 8px;
  font-size: 15px;
  line-height: 1.5;
}

.qn-textarea {
  width: 100%;
  margin-top: 10px;
}

.char-count {
  text-align: right;
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}

.auto-fill-hint {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  background-color: #e6f7ff;
  border-radius: 4px;
  margin-top: 12px;
  font-size: 13px;
  color: #1890ff;
}

.hint-icon {
  margin-right: 6px;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid #e8e8e8;
}

.submit-btn {
  min-width: 120px;
}

.draft-saved-content {
  text-align: center;
  padding: 20px 0;
}

.success-icon {
  font-size: 48px;
  color: #52c41a;
  margin-bottom: 15px;
}

.draft-hint {
  color: #999;
  font-size: 14px;
}
</style>