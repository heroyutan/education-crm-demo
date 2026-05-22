<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { api, login } from './api';

const token = ref(localStorage.getItem('crm_token'));
const currentUser = ref(null);
const activeTab = ref('students');
const keyword = ref('');
const loading = ref(false);
const error = ref('');

const loginForm = reactive({ username: 'admin', password: 'admin123456' });
const students = ref([]);
const courses = ref([]);
const leads = ref([]);

const studentForm = reactive({
  name: '',
  phone: '',
  guardian_name: '',
  age: null,
  school: '',
  status: 'potential',
  remark: '',
});

const courseForm = reactive({
  name: '',
  category: '',
  price: 0,
  lesson_count: 1,
  is_active: true,
  description: '',
});

const leadForm = reactive({
  name: '',
  phone: '',
  interested_course_id: '',
  source: 'online',
  status: 'new',
  next_follow_up_at: '',
  note: '',
});

const tabs = [
  { key: 'students', label: '学生', icon: 'GraduationCap' },
  { key: 'courses', label: '课程', icon: 'BookOpen' },
  { key: 'leads', label: '线索', icon: 'UsersRound' },
];

const stats = computed(() => [
  { label: '学生', value: students.value.length },
  { label: '课程', value: courses.value.length },
  { label: '销售线索', value: leads.value.length },
  { label: '待跟进', value: leads.value.filter((item) => !['won', 'lost'].includes(item.status)).length },
]);

function resetForms() {
  Object.assign(studentForm, { name: '', phone: '', guardian_name: '', age: null, school: '', status: 'potential', remark: '' });
  Object.assign(courseForm, { name: '', category: '', price: 0, lesson_count: 1, is_active: true, description: '' });
  Object.assign(leadForm, { name: '', phone: '', interested_course_id: '', source: 'online', status: 'new', next_follow_up_at: '', note: '' });
}

async function loadMe() {
  const { data } = await api.get('/auth/me');
  currentUser.value = data;
}

async function loadData() {
  if (!token.value) return;
  loading.value = true;
  error.value = '';
  try {
    const params = keyword.value ? { keyword: keyword.value } : {};
    const [studentRes, courseRes, leadRes] = await Promise.all([
      api.get('/students', { params }),
      api.get('/courses', { params }),
      api.get('/leads', { params }),
    ]);
    students.value = studentRes.data;
    courses.value = courseRes.data;
    leads.value = leadRes.data;
  } catch (err) {
    error.value = err.response?.data?.detail || '加载失败';
    if (err.response?.status === 401) logout();
  } finally {
    loading.value = false;
  }
}

async function handleLogin() {
  loading.value = true;
  error.value = '';
  try {
    await login(loginForm.username, loginForm.password);
    token.value = localStorage.getItem('crm_token');
    await loadMe();
    await loadData();
  } catch (err) {
    error.value = err.response?.data?.detail || '登录失败';
  } finally {
    loading.value = false;
  }
}

function logout() {
  localStorage.removeItem('crm_token');
  token.value = '';
  currentUser.value = null;
}

async function createStudent() {
  await api.post('/students', studentForm);
  resetForms();
  await loadData();
}

async function createCourse() {
  await api.post('/courses', courseForm);
  resetForms();
  await loadData();
}

async function createLead() {
  const payload = {
    ...leadForm,
    interested_course_id: leadForm.interested_course_id ? Number(leadForm.interested_course_id) : null,
    next_follow_up_at: leadForm.next_follow_up_at || null,
  };
  await api.post('/leads', payload);
  resetForms();
  await loadData();
}

async function removeItem(resource, id) {
  await api.delete(`/${resource}/${id}`);
  await loadData();
}

onMounted(async () => {
  if (token.value) {
    try {
      await loadMe();
      await loadData();
    } catch {
      logout();
    }
  }
});
</script>

<template>
  <main v-if="!token" class="login-shell">
    <section class="login-panel">
      <div>
        <p class="eyebrow">Education CRM</p>
        <h1>教育机构客户管理</h1>
      </div>
      <form class="form-grid" @submit.prevent="handleLogin">
        <label>
          用户名
          <input v-model="loginForm.username" autocomplete="username" />
        </label>
        <label>
          密码
          <input v-model="loginForm.password" type="password" autocomplete="current-password" />
        </label>
        <p v-if="error" class="error">{{ error }}</p>
        <button class="primary" type="submit" :disabled="loading">
          <UserRound :size="18" />
          登录
        </button>
      </form>
    </section>
  </main>

  <main v-else class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <GraduationCap :size="28" />
        <div>
          <strong>教育 CRM</strong>
          <span>{{ currentUser?.username }}</span>
        </div>
      </div>
      <nav>
        <button
          v-for="tab in tabs"
          :key="tab.key"
          :class="{ active: activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          <component :is="tab.icon" :size="18" />
          {{ tab.label }}
        </button>
      </nav>
      <button class="ghost logout" @click="logout">
        <LogOut :size="18" />
        退出
      </button>
    </aside>

    <section class="workspace">
      <header class="topbar">
        <div>
          <p class="eyebrow">工作台</p>
          <h1>招生与教务数据</h1>
        </div>
        <div class="search">
          <Search :size="18" />
          <input v-model="keyword" placeholder="搜索姓名、电话、课程" @keyup.enter="loadData" />
          <button class="icon-button" title="刷新" @click="loadData">
            <RefreshCcw :size="18" />
          </button>
        </div>
      </header>

      <p v-if="error" class="error">{{ error }}</p>

      <section class="stats-grid">
        <article v-for="stat in stats" :key="stat.label">
          <span>{{ stat.label }}</span>
          <strong>{{ stat.value }}</strong>
        </article>
      </section>

      <section v-if="activeTab === 'students'" class="content-grid">
        <form class="editor" @submit.prevent="createStudent">
          <h2>新增学生</h2>
          <input v-model="studentForm.name" required placeholder="姓名" />
          <input v-model="studentForm.phone" required placeholder="手机号" />
          <input v-model="studentForm.guardian_name" placeholder="家长姓名" />
          <input v-model.number="studentForm.age" type="number" min="1" placeholder="年龄" />
          <input v-model="studentForm.school" placeholder="学校" />
          <select v-model="studentForm.status">
            <option value="potential">潜在</option>
            <option value="active">在读</option>
            <option value="paused">暂停</option>
            <option value="graduated">结课</option>
          </select>
          <textarea v-model="studentForm.remark" placeholder="备注"></textarea>
          <button class="primary" type="submit"><Plus :size="18" /> 添加学生</button>
        </form>
        <div class="table-wrap">
          <table>
            <thead><tr><th>姓名</th><th>电话</th><th>家长</th><th>学校</th><th>状态</th><th></th></tr></thead>
            <tbody>
              <tr v-for="item in students" :key="item.id">
                <td>{{ item.name }}</td>
                <td>{{ item.phone }}</td>
                <td>{{ item.guardian_name || '-' }}</td>
                <td>{{ item.school || '-' }}</td>
                <td><span class="tag">{{ item.status }}</span></td>
                <td><button class="icon-button danger" @click="removeItem('students', item.id)"><Trash2 :size="16" /></button></td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section v-if="activeTab === 'courses'" class="content-grid">
        <form class="editor" @submit.prevent="createCourse">
          <h2>新增课程</h2>
          <input v-model="courseForm.name" required placeholder="课程名称" />
          <input v-model="courseForm.category" placeholder="类别" />
          <input v-model.number="courseForm.price" type="number" min="0" step="0.01" placeholder="价格" />
          <input v-model.number="courseForm.lesson_count" type="number" min="1" placeholder="课时数" />
          <label class="check"><input v-model="courseForm.is_active" type="checkbox" /> 启用课程</label>
          <textarea v-model="courseForm.description" placeholder="课程说明"></textarea>
          <button class="primary" type="submit"><Plus :size="18" /> 添加课程</button>
        </form>
        <div class="table-wrap">
          <table>
            <thead><tr><th>课程</th><th>类别</th><th>价格</th><th>课时</th><th>状态</th><th></th></tr></thead>
            <tbody>
              <tr v-for="item in courses" :key="item.id">
                <td>{{ item.name }}</td>
                <td>{{ item.category || '-' }}</td>
                <td>¥{{ item.price }}</td>
                <td>{{ item.lesson_count }}</td>
                <td><span class="tag">{{ item.is_active ? '启用' : '停用' }}</span></td>
                <td><button class="icon-button danger" @click="removeItem('courses', item.id)"><Trash2 :size="16" /></button></td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section v-if="activeTab === 'leads'" class="content-grid">
        <form class="editor" @submit.prevent="createLead">
          <h2>新增线索</h2>
          <input v-model="leadForm.name" required placeholder="客户姓名" />
          <input v-model="leadForm.phone" required placeholder="手机号" />
          <select v-model="leadForm.interested_course_id">
            <option value="">选择意向课程</option>
            <option v-for="course in courses" :key="course.id" :value="course.id">{{ course.name }}</option>
          </select>
          <select v-model="leadForm.source">
            <option value="online">线上咨询</option>
            <option value="phone">电话咨询</option>
            <option value="walk_in">到店</option>
            <option value="referral">转介绍</option>
            <option value="other">其他</option>
          </select>
          <select v-model="leadForm.status">
            <option value="new">新线索</option>
            <option value="contacted">已联系</option>
            <option value="trial">试听中</option>
            <option value="won">已报名</option>
            <option value="lost">已流失</option>
          </select>
          <input v-model="leadForm.next_follow_up_at" type="datetime-local" />
          <textarea v-model="leadForm.note" placeholder="跟进备注"></textarea>
          <button class="primary" type="submit"><Plus :size="18" /> 添加线索</button>
        </form>
        <div class="table-wrap">
          <table>
            <thead><tr><th>客户</th><th>电话</th><th>意向课程</th><th>来源</th><th>状态</th><th></th></tr></thead>
            <tbody>
              <tr v-for="item in leads" :key="item.id">
                <td>{{ item.name }}</td>
                <td>{{ item.phone }}</td>
                <td>{{ item.interested_course_name || '-' }}</td>
                <td>{{ item.source }}</td>
                <td><span class="tag">{{ item.status }}</span></td>
                <td><button class="icon-button danger" @click="removeItem('leads', item.id)"><Trash2 :size="16" /></button></td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </section>
  </main>
</template>

