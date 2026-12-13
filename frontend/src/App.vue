<template>
  <div class="app-layout">
    <aside class="sidebar">
      <h3 class="brand">ProductOS <span>AI</span></h3>

      <p class="menu-label">WORKSPACE</p>
      <div class="workspace">EduSmart</div>

      <p class="menu-label mt-4">PRODUCT MANAGEMENT</p>

      <a class="nav-item" :class="{ active: activePage === 'Dashboard' }" @click="activePage = 'Dashboard'">
        ▦ Dashboard
      </a>
      <a class="nav-item" :class="{ active: activePage === 'Customer Intelligence' }"
        @click="activePage = 'Customer Intelligence'">
        ◉ Customer Intelligence
      </a>
      <a class="nav-item" :class="{ active: activePage === 'Problem Discovery' }"
        @click="activePage = 'Problem Discovery'">
        ◈ Problem Discovery
      </a>
      <a class="nav-item" :class="{ active: activePage === 'Prioritisation' }" @click="activePage = 'Prioritisation'">
        ▤ Prioritisation
      </a>
      <a class="nav-item" :class="{ active: activePage === 'Experiments' }" @click="activePage = 'Experiments'">
        ◎ Experiments
      </a>
      <a class="nav-item" :class="{ active: activePage === 'AI Copilot' }" @click="activePage = 'AI Copilot'">
        ✨ AI Copilot
      </a>

      <div class="sidebar-footer">
        ProductOS AI<br />
        <small>Product Decision Intelligence</small>
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <div>
          <h5>Product Overview</h5>
          <small>Workspace / Dashboard</small>
        </div>
        <div class="profile">ProductOS Admin</div>
      </header>

      <CustomerIntelligence v-if="activePage === 'Customer Intelligence'" />
      <Problems v-else-if="activePage === 'Problem Discovery'" />
      <Prioritization v-else-if="activePage === 'Prioritisation'" />
      <Experiments v-else-if="activePage === 'Experiments'" />
      <Copilot v-else-if="activePage === 'AI Copilot'" />

      <section v-else class="dashboard-content">



        <div class="welcome">
          <div>
            <h2>Good to see you!</h2>
            <p>Here is what's happening with your product.</p>
          </div>
          <span class="industry-tag">EdTech Workspace</span>
        </div>

        <div v-if="loading" class="alert alert-info">
          Loading dashboard insights...
        </div>

        <div v-else-if="error" class="alert alert-danger">
          {{ error }}
          <button class="btn btn-sm btn-outline-danger ms-3" @click="fetchInsights">
            Retry
          </button>
        </div>

        <template v-else-if="insights">
          <div class="kpi-grid">
            <div class="kpi-card">
              <small>Total Feedback</small>
              <h2>{{ insights.total_feedback }}</h2>
              <span>Customer responses</span>
            </div>

            <div class="kpi-card">
              <small>Negative Feedback</small>
              <h2 class="negative">
                {{ insights.sentiment.Negative?.percentage ?? 0 }}%
              </h2>
              <span>Needs investigation</span>
            </div>

            <div class="kpi-card">
              <small>Positive Feedback</small>
              <h2 class="positive">
                {{ insights.sentiment.Positive?.percentage ?? 0 }}%
              </h2>
              <span>Positive signals</span>
            </div>

            <div class="kpi-card">
              <small>Problem Areas</small>
              <h2>{{ insights.product_problems.length }}</h2>
              <span>Potential opportunities</span>
            </div>
          </div>

          <div class="section-grid">
            <div class="panel">
              <h5>Sentiment Overview</h5>
              <div v-for="(item, name) in insights.sentiment" :key="name" class="metric-row">
                <div class="metric-heading">
                  <span>{{ name }}</span>
                  <strong>{{ item.percentage }}%</strong>
                </div>
                <div class="progress">
                  <div class="progress-bar" :class="barClass(name)" :style="{ width: item.percentage + '%' }">
                  </div>
                </div>
              </div>
            </div>

            <div class="panel">
              <h5>Feedback Categories</h5>
              <div v-for="(item, name) in insights.categories" :key="name" class="metric-row">
                <div class="metric-heading">
                  <span>{{ name }}</span>
                  <strong>{{ item.count }}</strong>
                </div>
                <div class="progress">
                  <div class="progress-bar category-bar" :style="{ width: item.percentage + '%' }">
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="panel problems-panel">
            <h5>Potential Product Problems</h5>
            <div v-for="problem in insights.product_problems" :key="problem.category" class="problem-item">
              <div>
                <strong>{{ problem.category }}</strong>
                <p>{{ problem.problem }}</p>
              </div>
              <span class="count-badge">
                {{ problem.negative_feedback_count }} complaint(s)
              </span>
            </div>
          </div>

          <div class="panel">
            <h5>Suggested Improvements</h5>
            <div v-for="item in insights.recommendations" :key="item.category" class="recommendation">
              <strong>{{ item.category }}</strong>
              <p>{{ item.suggestion }}</p>
            </div>
          </div>
        </template>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import CustomerIntelligence from './views/CustomerIntelligence.vue'
import Problems from './views/Problems.vue'
import Prioritization from './views/Prioritization.vue'
import Experiments from './views/Experiments.vue'
import Copilot from './views/Copilot.vue'
const activePage = ref('Dashboard')

const insights = ref(null)
const loading = ref(true)
const error = ref('')

const API_URL = 'http://127.0.0.1:5000'

function barClass(name) {
  return {
    Negative: 'negative-bar',
    Positive: 'positive-bar',
    Neutral: 'neutral-bar'
  }[name] || 'category-bar'
}


async function fetchInsights() {
  loading.value = true
  error.value = ''

  try {
    const token = localStorage.getItem('token')

    const response = await axios.get(
      `${API_URL}/api/dashboard/insights`,
      {
        params: { workspace_id: 1 },
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    insights.value = response.data.insights

  } catch (err) {
    // Demo data for the public website
    insights.value = {
      total_feedback: 6,

      sentiment: {
        Negative: { count: 3, percentage: 50 },
        Positive: { count: 2, percentage: 33.33 },
        Neutral: { count: 1, percentage: 16.67 }
      },

      categories: {
        Content: { count: 3, percentage: 50 },
        "User Experience": { count: 1, percentage: 16.67 },
        Performance: { count: 1, percentage: 16.67 },
        Other: { count: 1, percentage: 16.67 }
      },

      product_problems: [
        {
          category: "User Experience",
          problem: "Students face difficulties navigating course content.",
          negative_feedback_count: 1
        },
        {
          category: "Content",
          problem: "Course material needs clearer explanations.",
          negative_feedback_count: 1
        },
        {
          category: "Performance",
          problem: "Users report slow course loading.",
          negative_feedback_count: 1
        }
      ],

      recommendations: [
        {
          category: "User Experience",
          suggestion: "Simplify navigation and improve the learning experience."
        },
        {
          category: "Content",
          suggestion: "Improve course explanations and learning materials."
        },
        {
          category: "Performance",
          suggestion: "Investigate loading delays and optimise performance."
        }
      ]
    }

    error.value = ''

  } finally {
    loading.value = false
  }
}
onMounted(fetchInsights)

</script>

<style>
* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: Arial, sans-serif;
  background: #f5f6fa;
  color: #20243a;
}

.app-layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 250px;
  background: #171a2d;
  color: white;
  padding: 26px 18px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.brand {
  font-weight: 750;
  margin-bottom: 38px;
}

.brand span {
  color: #9a86ff;
}

.menu-label {
  font-size: 10px;
  letter-spacing: 1px;
  color: #8e93aa;
  font-weight: bold;
  margin-bottom: 13px;
}

.workspace {
  padding: 12px;
  border: 1px solid #373b52;
  border-radius: 8px;
}

.nav-item {
  padding: 12px;
  margin: 3px 0;
  color: #b9bed0;
  text-decoration: none;
  border-radius: 7px;
  font-size: 13px;
}

.nav-item.active {
  background: #393451;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #b9bed0;
  font-size: 12px;
}

.main-content {
  flex: 1;
  min-width: 0;
}

.topbar {
  background: white;
  padding: 19px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #e8e9ef;
}

.topbar h5 {
  margin: 0;
}

.topbar small {
  color: #85899b;
}

.profile {
  background: #f0edff;
  color: #6350b5;
  padding: 10px 15px;
  border-radius: 8px;
  font-size: 13px;
}

.dashboard-content {
  padding: 30px;
  max-width: 1400px;
  margin: auto;
}

.welcome {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.welcome h2 {
  font-size: 25px;
  font-weight: 700;
}

.welcome p {
  color: #85899b;
}

.industry-tag {
  background: #eeeaff;
  color: #6654b5;
  padding: 9px 14px;
  border-radius: 20px;
  font-size: 12px;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 17px;
  margin-bottom: 22px;
}

.kpi-card,
.panel {
  background: white;
  padding: 22px;
  border: 1px solid #ececf2;
  border-radius: 12px;
  margin-bottom: 18px;
}

.kpi-card small {
  color: #777c90;
}

.kpi-card h2 {
  font-size: 29px;
  font-weight: bold;
  margin: 12px 0 5px;
}

.kpi-card span {
  font-size: 12px;
  color: #9094a5;
}

.negative {
  color: #df6464;
}

.positive {
  color: #20a477;
}

.section-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
}

.panel h5 {
  font-size: 15px;
  font-weight: bold;
  margin-bottom: 24px;
}

.metric-row {
  margin-bottom: 20px;
}

.metric-heading {
  display: flex;
  justify-content: space-between;
  margin-bottom: 9px;
  font-size: 13px;
}

.progress {
  height: 8px;
  background: #eff0f5;
  border-radius: 10px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  border-radius: 10px;
}

.negative-bar {
  background: #e36c6c;
}

.positive-bar {
  background: #2bb68a;
}

.neutral-bar {
  background: #e2ad4e;
}

.category-bar {
  background: #8371d6;
}

.problem-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid #eeeeF3;
  padding: 14px 0;
}

.problem-item p,
.recommendation p {
  font-size: 13px;
  color: #85899b;
  margin: 7px 0 0;
}

.count-badge {
  background: #fff0f0;
  color: #c45b5b;
  padding: 7px 10px;
  border-radius: 7px;
  white-space: nowrap;
  font-size: 11px;
}

.recommendation {
  padding: 12px 0;
  border-bottom: 1px solid #eeeef3;
}

@media (max-width: 900px) {
  .sidebar {
    width: 190px;
  }

  .kpi-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 650px) {
  .sidebar {
    display: none;
  }

  .dashboard-content {
    padding: 16px;
  }

  .section-grid {
    grid-template-columns: 1fr;
  }

  .welcome {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
