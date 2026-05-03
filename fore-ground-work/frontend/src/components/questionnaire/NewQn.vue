<template>
<div>
  <div class="main-container">
    <div class="sidebar">
      <h3 class="sidebar-title">题型</h3>
      <div class="question-types">
        <div 
          class="type-card" 
          draggable="true"
          @dragstart="handleDragStart($event, 'single')"
        >
          <a-icon type="check-circle" class="type-icon" />
          <span>单选题</span>
        </div>
        <div 
          class="type-card" 
          draggable="true"
          @dragstart="handleDragStart($event, 'multi')"
        >
          <a-icon type="check-square" class="type-icon" />
          <span>多选题</span>
        </div>
        <div 
          class="type-card" 
          draggable="true"
          @dragstart="handleDragStart($event, 'text')"
        >
          <a-icon type="form" class="type-icon" />
          <span>填空题</span>
        </div>
      </div>
      
      <h3 class="sidebar-title" style="margin-top: 30px;">模板库</h3>
      <div class="template-list">
        <a-button type="link" @click="showTemplateModal = true">
          <a-icon type="file-add" /> 从模板创建
        </a-button>
      </div>
      
      <h3 class="sidebar-title" style="margin-top: 30px;">草稿</h3>
      <div class="draft-list">
        <a-button type="link" @click="loadDraft">
          <a-icon type="save" /> 加载草稿
        </a-button>
      </div>
    </div>
    
    <div class="editor-area">
      <div class="qn-title-section">
        <span class="label">问卷标题:</span>
        <a-input 
          class="title-input" 
          v-model="qn.title" 
          placeholder="请输入问卷标题"
        />
      </div>
      
      <div class="qn-responsible-section">
        <span class="label">负责人:</span>
        <a-input 
          class="responsible-input" 
          v-model="qn.responsible_user" 
          placeholder="请输入负责人用户名（可选）"
        />
      </div>
      
      <div 
        class="drop-area"
        @dragover="handleDragOver"
        @drop="handleDrop"
        v-if="qn.q.length === 0"
      >
        <a-icon type="plus-circle" class="drop-icon" />
        <p>从左侧拖拽题型到此处，或点击下方按钮添加题目</p>
        <a-button type="primary" @click="addSingle">
          <a-icon type="plus" /> 添加单选题
        </a-button>
        <a-button type="primary" style="margin-left: 10px;" @click="addMulti">
          <a-icon type="plus" /> 添加多选题
        </a-button>
        <a-button type="primary" style="margin-left: 10px;" @click="addText">
          <a-icon type="plus" /> 添加填空题
        </a-button>
      </div>
      
      <div 
        class="questions-list"
        @dragover="handleDragOver"
        @drop="handleDrop"
        v-if="qn.q.length > 0"
      >
        <div 
          v-for="(q, index) in qn.q" 
          :key="q.id || index"
          class="question-card"
          :class="{ 'question-expanded': expandedIndex === index }"
        >
          <div class="question-header" @click="toggleExpand(index)">
            <div class="order-buttons" @click.stop>
              <a-icon 
                type="up" 
                class="order-btn"
                :class="{ 'disabled': index === 0 }"
                @click="moveUp(index)"
              />
              <a-icon 
                type="down" 
                class="order-btn"
                :class="{ 'disabled': index === qn.q.length - 1 }"
                @click="moveDown(index)"
              />
            </div>
            <span class="question-number">{{ index + 1 }}.</span>
            <span class="question-type">{{ getTypeLabel(q.type) }}</span>
            <span class="question-title-preview">{{ q.name || '未命名题目' }}</span>
            <a-switch 
              v-model="q.required" 
              checked-children="必填" 
              un-checked-children="选填"
              size="small"
              style="margin-left: auto;"
              @click.stop
            />
            <a-icon 
              type="delete" 
              class="delete-icon" 
              @click.stop="removeQ(index)"
            />
          </div>
          
          <div class="question-body" v-show="expandedIndex === index">
            <div class="form-item">
              <span class="form-label">题目标题:</span>
              <a-input 
                class="form-input" 
                v-model="q.name" 
                placeholder="请输入题目标题"
              />
            </div>
            
            <div v-if="q.type !== 'text'" class="form-item">
              <span class="form-label">选项数:</span>
              <a-input-number 
                :min="2" 
                :max="10" 
                v-model="q.cnum"
                @change="onOptionNumChange(index)"
              />
            </div>
            
            <div v-if="q.type !== 'text'" class="options-section">
              <div 
                v-for="(choice, cIndex) in q.choices" 
                :key="cIndex"
                class="option-item"
              >
                <span class="option-label">{{ String.fromCharCode(65 + cIndex) }}.</span>
                <a-input 
                  class="option-input" 
                  v-model="q.choices[cIndex]" 
                  :placeholder="'请输入选项' + String.fromCharCode(65 + cIndex)"
                />
                <a-icon 
                  v-if="q.cnum > 2"
                  type="minus-circle" 
                  class="remove-option" 
                  @click="removeOption(index, cIndex)"
                />
              </div>
              <a-button 
                v-if="q.cnum < 10"
                type="dashed" 
                class="add-option-btn"
                @click="addOption(index)"
              >
                <a-icon type="plus" /> 添加选项
              </a-button>
            </div>
            
            <div class="form-item" v-if="q.type === 'text'">
              <span class="form-label">提示文本:</span>
              <a-input 
                class="form-input" 
                v-model="q.placeholder" 
                placeholder="请输入提示文本（可选）"
              />
            </div>
          </div>
        </div>
        
        <div class="add-question-buttons">
          <a-button type="dashed" class="add-btn" @click="addSingle">
            <a-icon type="plus" /> 添加单选题
          </a-button>
          <a-button type="dashed" class="add-btn" @click="addMulti">
            <a-icon type="plus" /> 添加多选题
          </a-button>
          <a-button type="dashed" class="add-btn" @click="addText">
            <a-icon type="plus" /> 添加填空题
          </a-button>
        </div>
      </div>
      
      <div class="action-buttons">
        <a-button @click="saveDraft">
          <a-icon type="save" /> 保存草稿
        </a-button>
        <a-button type="primary" @click="createTaskModalVisible = true" v-if="qn.q.length > 0">
          <a-icon type="project" /> 创建任务
        </a-button>
        <a-button type="primary" class="submit-btn" @click="newQn">
          <a-icon type="check" /> 发布问卷
        </a-button>
      </div>
    </div>
  </div>
  
  <a-modal 
    title="选择模板" 
    v-model="showTemplateModal"
    :footer="null"
    width="800px"
  >
    <div class="template-modal-content">
      <a-radio-group v-model="selectedCategory" @change="loadTemplates" style="margin-bottom: 20px;">
        <a-radio-button value="">全部</a-radio-button>
        <a-radio-button value="教育">教育类</a-radio-button>
        <a-radio-button value="医疗">医疗类</a-radio-button>
        <a-radio-button value="满意度">满意度调查</a-radio-button>
        <a-radio-button value="其他">其他</a-radio-button>
      </a-radio-group>
      
      <div class="template-grid" v-loading="templateLoading">
        <div 
          v-for="template in templates" 
          :key="template.id"
          class="template-card"
          @click="selectTemplate(template)"
          :class="{ 'template-selected': selectedTemplate && selectedTemplate.id === template.id }"
        >
          <div class="template-card-header">
            <a-icon type="file-text" class="template-icon" />
            <span class="template-category">{{ template.category || '通用' }}</span>
          </div>
          <div class="template-card-body">
            <h4 class="template-title">{{ template.title }}</h4>
            <p class="template-desc" v-if="template.description">{{ template.description }}</p>
            <div class="template-stats">
              <span><a-icon type="check-circle" /> 选择题: {{ template.select_question_num }}</span>
              <span><a-icon type="form" /> 填空题: {{ template.fill_question_num }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="template-modal-footer" style="margin-top: 20px;">
        <a-button @click="showTemplateModal = false">取消</a-button>
        <a-button 
          type="primary" 
          :disabled="!selectedTemplate"
          @click="useTemplate"
        >
          使用此模板
        </a-button>
      </div>
    </div>
  </a-modal>
  
  <a-modal 
    title="创建任务" 
    v-model="createTaskModalVisible"
    @ok="createTask"
    confirmLoading="taskCreating"
  >
    <a-form layout="vertical">
      <a-form-item label="任务标题">
        <a-input v-model="taskForm.title" placeholder="请输入任务标题" />
      </a-form-item>
      <a-form-item label="任务描述">
        <a-textarea v-model="taskForm.description" placeholder="请输入任务描述" :rows="3" />
      </a-form-item>
      <a-form-item label="负责人">
        <a-input v-model="taskForm.responsible_user" placeholder="请输入负责人用户名" />
      </a-form-item>
      <a-form-item label="需要多少份回答">
        <a-input-number v-model="taskForm.total_responses_needed" :min="1" :max="10000" />
      </a-form-item>
    </a-form>
  </a-modal>
  
  <a-modal 
    title="选择草稿" 
    v-model="showDraftModal"
    :footer="null"
    width="600px"
  >
    <div class="draft-list-modal" v-loading="draftLoading">
      <div v-if="drafts.length === 0" class="empty-draft">
        <a-empty description="暂无草稿" />
      </div>
      <div 
        v-else
        v-for="draft in drafts" 
        :key="draft.id"
        class="draft-item"
        @click="loadSelectedDraft(draft)"
      >
        <div class="draft-item-header">
          <a-icon type="save" class="draft-icon" />
          <span class="draft-title">{{ draft.title }}</span>
        </div>
        <div class="draft-item-meta">
          <span>更新时间: {{ draft.updated_at }}</span>
        </div>
      </div>
    </div>
  </a-modal>
</div>
</template>

<script>
import axios from 'axios'

export default {
  data: function () {
    return {
      qn: {
        title: '',
        responsible_user: '',
        q: []
      },
      expandedIndex: -1,
      dragType: null,
      showTemplateModal: false,
      selectedCategory: '',
      templates: [],
      templateLoading: false,
      selectedTemplate: null,
      showDraftModal: false,
      drafts: [],
      draftLoading: false,
      createTaskModalVisible: false,
      taskForm: {
        title: '',
        description: '',
        responsible_user: '',
        total_responses_needed: 100
      },
      taskCreating: false,
      questionIdCounter: 0
    }
  },
  computed: {
    questionTypeMap() {
      return {
        'single': '单选题',
        'multi': '多选题',
        'text': '填空题'
      }
    }
  },
  methods: {
    getTypeLabel(type) {
      return this.questionTypeMap[type] || type
    },
    generateQuestionId() {
      return 'q_' + (++this.questionIdCounter)
    },
    handleDragStart(e, type) {
      this.dragType = type
      e.dataTransfer.effectAllowed = 'copy'
    },
    handleDragOver(e) {
      e.preventDefault()
      e.dataTransfer.dropEffect = 'copy'
    },
    handleDrop(e) {
      e.preventDefault()
      if (this.dragType) {
        this.addQuestionByType(this.dragType)
        this.dragType = null
      }
    },
    moveUp(index) {
      if (index === 0) return
      const temp = this.qn.q[index - 1]
      this.$set(this.qn.q, index - 1, this.qn.q[index])
      this.$set(this.qn.q, index, temp)
    },
    moveDown(index) {
      if (index === this.qn.q.length - 1) return
      const temp = this.qn.q[index + 1]
      this.$set(this.qn.q, index + 1, this.qn.q[index])
      this.$set(this.qn.q, index, temp)
    },
    addQuestionByType(type) {
      const newIndex = this.qn.q.length
      let newQuestion = null
      
      if (type === 'single' || type === 'multi') {
        newQuestion = {
          id: this.generateQuestionId(),
          type: type,
          name: '',
          cnum: 2,
          choices: ['选项A', '选项B'],
          required: true,
          order: newIndex
        }
      } else if (type === 'text') {
        newQuestion = {
          id: this.generateQuestionId(),
          type: type,
          name: '',
          required: true,
          placeholder: '',
          order: newIndex
        }
      }
      
      if (newQuestion) {
        this.qn.q.push(newQuestion)
        this.expandedIndex = newIndex
      }
    },
    addSingle() {
      this.addQuestionByType('single')
    },
    addMulti() {
      this.addQuestionByType('multi')
    },
    addText() {
      this.addQuestionByType('text')
    },
    removeQ(index) {
      this.qn.q.splice(index, 1)
      if (this.expandedIndex === index) {
        this.expandedIndex = -1
      } else if (this.expandedIndex > index) {
        this.expandedIndex--
      }
    },
    toggleExpand(index) {
      if (this.expandedIndex === index) {
        this.expandedIndex = -1
      } else {
        this.expandedIndex = index
      }
    },
    onOptionNumChange(index) {
      const q = this.qn.q[index]
      if (q.cnum > q.choices.length) {
        while (q.choices.length < q.cnum) {
          q.choices.push('')
        }
      } else if (q.cnum < q.choices.length) {
        q.choices = q.choices.slice(0, q.cnum)
      }
    },
    addOption(index) {
      const q = this.qn.q[index]
      if (q.cnum < 10) {
        q.cnum++
        q.choices.push('')
      }
    },
    removeOption(index, cIndex) {
      const q = this.qn.q[index]
      if (q.cnum > 2) {
        q.cnum--
        q.choices.splice(cIndex, 1)
      }
    },
    loadTemplates() {
      this.templateLoading = true
      axios.post('/paper/get_templates/', {
        category: this.selectedCategory
      }).then(response => {
        const resp = response.data
        if (resp.code === 3) {
          this.templates = resp.templates
        }
        this.templateLoading = false
      }).catch(error => {
        console.error(error)
        this.templateLoading = false
      })
    },
    selectTemplate(template) {
      this.selectedTemplate = template
    },
    useTemplate() {
      if (!this.selectedTemplate) return
      
      this.qn.title = this.selectedTemplate.title + ' (副本)'
      this.qn.q = []
      
      const allQuestions = []
      
      this.selectedTemplate.Question_select.forEach((q, idx) => {
        allQuestions.push({
          id: this.generateQuestionId(),
          type: q.type === '单选' ? 'single' : 'multi',
          name: q.title,
          cnum: q.option_num,
          choices: q.options.map(o => o.text),
          required: q.required !== false,
          order: allQuestions.length
        })
      })
      
      this.selectedTemplate.Question_fill.forEach((q, idx) => {
        allQuestions.push({
          id: this.generateQuestionId(),
          type: 'text',
          name: q.title,
          required: q.required !== false,
          placeholder: '',
          order: allQuestions.length
        })
      })
      
      this.qn.q = allQuestions
      this.showTemplateModal = false
      this.selectedTemplate = null
    },
    loadDraft() {
      this.draftLoading = true
      this.showDraftModal = true
      
      axios.post('/paper/get_draft/', {}).then(response => {
        const resp = response.data
        if (resp.code === 3) {
          this.drafts = resp.drafts || []
        }
        this.draftLoading = false
      }).catch(error => {
        console.error(error)
        this.draftLoading = false
      })
    },
    loadSelectedDraft(draft) {
      axios.post('/paper/get_draft/', {
        draft_id: draft.id
      }).then(response => {
        const resp = response.data
        if (resp.code === 3 && resp.draft) {
          this.qn.title = resp.draft.title
          this.qn.q = resp.draft.questions || []
          this.qn.q.forEach(q => {
            q.id = this.generateQuestionId()
          })
          this.$message.success('草稿加载成功')
        }
        this.showDraftModal = false
      }).catch(error => {
        console.error(error)
        this.$message.error('加载草稿失败')
      })
    },
    saveDraft() {
      const questionsData = this.qn.q.map(q => {
        return { ...q }
      })
      
      axios.post('/paper/save_draft/', {
        title: this.qn.title || '未命名问卷',
        questions: questionsData
      }).then(response => {
        const resp = response.data
        if (resp.code === 3) {
          this.$message.success('草稿保存成功')
        } else {
          this.$message.error('保存草稿失败')
        }
      }).catch(error => {
        console.error(error)
        this.$message.error('保存草稿失败')
      })
    },
    createTask() {
      this.taskCreating = true
      
      axios.post('/paper/create/', {
        title: this.qn.title,
        responsible_user: this.taskForm.responsible_user || this.qn.responsible_user,
        select_question_num: this.qn.q.filter(q => q.type !== 'text').length,
        fill_question_num: this.qn.q.filter(q => q.type === 'text').length,
        Question_select: this.formatSelectQuestions(),
        Question_fill: this.formatFillQuestions()
      }).then(response => {
        const resp = response.data
        if (resp.code === 3) {
          const paperId = resp.id
          
          axios.post('/mission/create/', {
            title: this.taskForm.title || this.qn.title + ' - 推广任务',
            description: this.taskForm.description,
            responsible_user: this.taskForm.responsible_user,
            paper_id: paperId,
            paper_title: this.qn.title,
            total_responses_needed: this.taskForm.total_responses_needed
          }).then(taskResp => {
            if (taskResp.data.code === 3) {
              this.$message.success('问卷和任务创建成功')
              this.createTaskModalVisible = false
              this.taskCreating = false
              this.$router.push({ path: '/guide/qnHome' })
            } else {
              this.$message.success('问卷创建成功，但任务创建失败')
              this.createTaskModalVisible = false
              this.taskCreating = false
              this.$router.push({ path: '/guide/qnHome' })
            }
          }).catch(error => {
            console.error(error)
            this.$message.success('问卷创建成功')
            this.createTaskModalVisible = false
            this.taskCreating = false
            this.$router.push({ path: '/guide/qnHome' })
          })
        } else {
          this.$message.error('创建问卷失败')
          this.taskCreating = false
        }
      }).catch(error => {
        console.error(error)
        this.$message.error('创建问卷失败')
        this.taskCreating = false
      })
    },
    formatSelectQuestions() {
      return this.qn.q
        .filter(q => q.type !== 'text')
        .map((q, idx) => ({
          title: q.name,
          option_num: q.cnum,
          mytype: q.type === 'single' ? '单选' : '多选',
          required: q.required,
          order: idx,
          option: q.choices.map((text, oIdx) => ({
            text: text,
            order: oIdx
          }))
        }))
    },
    formatFillQuestions() {
      return this.qn.q
        .filter(q => q.type === 'text')
        .map((q, idx) => ({
          title: q.name,
          required: q.required,
          order: idx
        }))
    },
    isNULL(data) {
      return data == null || (typeof data === 'string' && data.trim() === '')
    },
    newQn: function () {
      if (this.isNULL(this.qn.title)) {
        this.$message.warning('请填写问卷标题!')
        return
      }
      if (this.qn.q.length === 0) {
        this.$message.warning('请至少添加一个问题')
        return
      }
      
      for (let i = 0; i < this.qn.q.length; i++) {
        let que = this.qn.q[i]
        if (this.isNULL(que.name)) {
          this.$message.warning('问题' + (i + 1) + '的标题为空')
          this.expandedIndex = i
          return
        }
        if (que.type !== 'text') {
          if (que.choices.length !== que.cnum) {
            this.$message.warning('问题' + (i + 1) + '的选项数不匹配')
            this.expandedIndex = i
            return
          }
          for (let j = 0; j < que.choices.length; j++) {
            if (this.isNULL(que.choices[j])) {
              this.$message.warning('问题' + (i + 1) + '的选项' + String.fromCharCode(65 + j) + '为空')
              this.expandedIndex = i
              return
            }
          }
        }
      }
      
      var tSelectQ = this.formatSelectQuestions()
      var tFillQ = this.formatFillQuestions()
      
      axios
        .post('/paper/create/', {
          title: this.qn.title,
          responsible_user: this.qn.responsible_user,
          select_question_num: tSelectQ.length,
          fill_question_num: tFillQ.length,
          Question_select: tSelectQ,
          Question_fill: tFillQ
        })
        .then((response) => {
          var resp = response.data
          if (resp.code === 3) {
            this.$message.success('创建问卷成功')
            this.$router.push({ path: '/guide/qnHome' })
          }
        })
        .catch((error) => this.$message.error(error))
    }
  },
  watch: {
    showTemplateModal(val) {
      if (val) {
        this.loadTemplates()
      }
    }
  }
}
</script>

<style scoped>
.main-container {
  display: flex;
  min-height: calc(100vh - 64px);
  padding: 20px;
  background-color: #f0f2f5;
}

.sidebar {
  width: 220px;
  padding: 20px;
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-right: 20px;
  flex-shrink: 0;
}

.sidebar-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 15px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}

.question-types {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.type-card {
  display: flex;
  align-items: center;
  padding: 12px 15px;
  background-color: #fafafa;
  border: 1px dashed #d9d9d9;
  border-radius: 4px;
  cursor: grab;
  transition: all 0.3s;
}

.type-card:hover {
  background-color: #e6f7ff;
  border-color: #1890ff;
}

.type-icon {
  font-size: 18px;
  margin-right: 10px;
  color: #1890ff;
}

.template-list, .draft-list {
  text-align: center;
}

.editor-area {
  flex: 1;
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  padding: 30px;
}

.qn-title-section, .qn-responsible-section {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.label {
  font-size: 16px;
  font-weight: 600;
  margin-right: 15px;
  white-space: nowrap;
}

.title-input {
  flex: 1;
  max-width: 500px;
  font-size: 16px;
  height: 40px;
}

.responsible-input {
  max-width: 300px;
}

.drop-area {
  border: 2px dashed #d9d9d9;
  border-radius: 4px;
  padding: 60px 20px;
  text-align: center;
  color: #999;
  background-color: #fafafa;
  margin: 20px 0;
}

.drop-icon {
  font-size: 48px;
  color: #1890ff;
  margin-bottom: 20px;
}

.drop-area p {
  margin-bottom: 20px;
  font-size: 14px;
}

.questions-list {
  margin: 20px 0;
}

.question-card {
  border: 1px solid #e8e8e8;
  border-radius: 4px;
  margin-bottom: 15px;
  overflow: hidden;
  transition: all 0.3s;
}

.question-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.question-header {
  display: flex;
  align-items: center;
  padding: 15px 20px;
  background-color: #fafafa;
  cursor: pointer;
}

.order-buttons {
  display: flex;
  flex-direction: column;
  margin-right: 10px;
}

.order-btn {
  font-size: 12px;
  color: #1890ff;
  cursor: pointer;
  line-height: 1;
}

.order-btn:hover:not(.disabled) {
  color: #40a9ff;
}

.order-btn.disabled {
  color: #d9d9d9;
  cursor: not-allowed;
}

.question-number {
  font-weight: 600;
  margin-right: 8px;
}

.question-type {
  display: inline-block;
  padding: 2px 8px;
  background-color: #e6f7ff;
  color: #1890ff;
  border-radius: 4px;
  font-size: 12px;
  margin-right: 15px;
}

.question-title-preview {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #666;
}

.delete-icon {
  color: #ff4d4f;
  margin-left: 15px;
  cursor: pointer;
  font-size: 16px;
}

.delete-icon:hover {
  color: #ff7875;
}

.question-body {
  padding: 20px;
  border-top: 1px solid #e8e8e8;
}

.form-item {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.form-label {
  width: 80px;
  font-size: 14px;
  color: #666;
  flex-shrink: 0;
}

.form-input {
  flex: 1;
  max-width: 400px;
}

.options-section {
  margin: 15px 0 0 80px;
}

.option-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.option-label {
  width: 24px;
  font-weight: 600;
  color: #666;
}

.option-input {
  flex: 1;
  max-width: 350px;
}

.remove-option {
  color: #ff4d4f;
  margin-left: 10px;
  cursor: pointer;
}

.add-option-btn {
  width: 100%;
  margin-top: 5px;
}

.add-question-buttons {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px dashed #e8e8e8;
}

.add-btn {
  min-width: 120px;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #e8e8e8;
}

.submit-btn {
  min-width: 120px;
}

.template-modal-content {
  padding: 10px 0;
}

.template-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.template-card {
  border: 2px solid #e8e8e8;
  border-radius: 8px;
  padding: 15px;
  cursor: pointer;
  transition: all 0.3s;
}

.template-card:hover {
  border-color: #1890ff;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.2);
}

.template-selected {
  border-color: #1890ff;
  background-color: #e6f7ff;
}

.template-card-header {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.template-icon {
  font-size: 24px;
  color: #1890ff;
  margin-right: 10px;
}

.template-category {
  padding: 2px 8px;
  background-color: #f0f0f0;
  border-radius: 4px;
  font-size: 12px;
  color: #666;
}

.template-title {
  margin: 0 0 8px 0;
  font-size: 15px;
  font-weight: 600;
}

.template-desc {
  font-size: 13px;
  color: #666;
  margin: 0 0 10px 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.template-stats {
  display: flex;
  gap: 15px;
  font-size: 12px;
  color: #999;
}

.template-modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.draft-list-modal {
  max-height: 400px;
  overflow-y: auto;
}

.empty-draft {
  padding: 40px;
  text-align: center;
}

.draft-item {
  padding: 15px;
  border: 1px solid #e8e8e8;
  border-radius: 4px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.draft-item:hover {
  border-color: #1890ff;
  background-color: #fafafa;
}

.draft-item-header {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.draft-icon {
  font-size: 18px;
  color: #1890ff;
  margin-right: 10px;
}

.draft-title {
  font-weight: 600;
}

.draft-item-meta {
  font-size: 12px;
  color: #999;
}

.question-expanded {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12);
}
</style>