<template>
    <div class="problems-page">
        <div class="page-heading">
            <div>
                <h2>Problem Discovery</h2>
                <p>Identify customer pain points and product opportunities.</p>
            </div>
            <span class="workspace-tag">EduSmart · EdTech</span>
        </div>

        <div class="summary-card">
            <div>
                <span>Potential Problems Identified</span>
                <h2>{{ problems.length }}</h2>
                <small>Based on negative customer feedback</small>
            </div>
            <div class="problem-icon">◎</div>
        </div>

        <div v-if="loading" class="alert alert-info">
            Loading potential product problems...
        </div>

        <div v-else-if="error" class="alert alert-danger">
            {{ error }}
            <button class="btn btn-sm btn-outline-danger ms-2" @click="fetchProblems">
                Retry
            </button>
        </div>

        <template v-else>
            <div class="section-heading">
                <h5>Identified Problems</h5>
                <span>{{ problems.length }} opportunities to investigate</span>
            </div>

            <div v-if="problems.length === 0" class="empty-state">
                No negative feedback has been identified yet.
            </div>

            <div v-for="(problem, index) in problems" :key="problem.category" class="problem-card">

                <div class="card-top">
                    <div class="problem-number">
                        PROBLEM 0{{ index + 1 }}
                    </div>
                    <select class="form-select form-select-sm status-select" :value="problem.status"
                        @change="updateStatus(problem, $event.target.value)">
                        <option>Needs validation</option>
                        <option>Under investigation</option>
                        <option>Validated</option>
                    </select>
                </div>

                <h4>{{ problem.title }}</h4>

                <span class="category-tag">
                    {{ problem.category }}
                </span>

                <div class="problem-section">
                    <label>Problem Statement</label>
                    <p>{{ problem.problem_statement }}</p>
                </div>

                <div class="problem-section">
                    <label>Potential Opportunity</label>
                    <p>{{ problem.opportunity }}</p>
                </div>

                <div class="evidence-box">
                    <div class="evidence-heading">
                        <strong>Customer Evidence</strong>
                        <span>
                            {{ problem.negative_feedback_count }} complaint(s)
                        </span>
                    </div>

                    <div v-for="item in problem.evidence" :key="item.feedback_id" class="evidence-item">

                        <p>"{{ item.feedback_text }}"</p>

                        <div class="evidence-meta">
                            <span>Feedback #{{ item.feedback_id }}</span>
                            <span>Rating: {{ item.rating ?? 'N/A' }}/5</span>
                            <span>{{ item.source || 'Unknown source' }}</span>
                        </div>
                    </div>
                </div>
            </div>
        </template>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const problems = ref([])
const loading = ref(true)
const error = ref('')

async function fetchProblems() {
    loading.value = true
    error.value = ''

    try {
        const token = localStorage.getItem('token')

        const response = await axios.get(
            'http://127.0.0.1:5000/api/problems',
            {
                params: { workspace_id: 1 },
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        problems.value = response.data.problems || []

    } catch (err) {
        error.value = err.response?.data?.error ||
            'Unable to load potential product problems.'
    } finally {
        loading.value = false
    }
}
async function updateStatus(problem, newStatus) {
    try {
        const token = localStorage.getItem('token')

        await axios.put(
            'http://127.0.0.1:5000/api/problems/status',
            {
                workspace_id: 1,
                category: problem.category,
                status: newStatus
            },
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        problem.status = newStatus

    } catch (err) {
        alert(
            err.response?.data?.error ||
            'Unable to update problem status.'
        )

        await fetchProblems()
    }
}

onMounted(fetchProblems)
</script>

<style scoped>
.status-select {
    width: 190px;
    background-color: #fff8e8;
    color: #a7792e;
    border-radius: 7px;
    font-size: 12px;
    border: 1px solid #f0dfb9;
}

.problems-page {
    padding: 30px;
    max-width: 1250px;
    margin: auto;
}

.page-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 25px;
}

.page-heading h2 {
    font-size: 25px;
    font-weight: 700;
}

.page-heading p {
    color: #85899b;
}

.workspace-tag {
    background: #eeeaff;
    color: #6654b5;
    padding: 10px 14px;
    border-radius: 20px;
    font-size: 12px;
}

.summary-card {
    background: white;
    border: 1px solid #ececf2;
    border-radius: 12px;
    padding: 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 28px;
}

.summary-card span,
.summary-card small {
    color: #85899b;
    font-size: 13px;
}

.summary-card h2 {
    font-size: 30px;
    font-weight: bold;
    margin: 10px 0;
}

.problem-icon {
    font-size: 38px;
    color: #806bd0;
    background: #f0edff;
    padding: 10px 20px;
    border-radius: 12px;
}

.section-heading {
    display: flex;
    justify-content: space-between;
    margin-bottom: 18px;
}

.section-heading h5 {
    font-weight: bold;
}

.section-heading span {
    font-size: 12px;
    color: #85899b;
}

.problem-card {
    background: white;
    border: 1px solid #ececf2;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 18px;
}

.card-top {
    display: flex;
    justify-content: space-between;
    margin-bottom: 18px;
}

.problem-number {
    color: #8170c8;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
}

.status-tag {
    background: #fff5df;
    color: #a7792e;
    padding: 7px 11px;
    border-radius: 7px;
    font-size: 11px;
}

.problem-card h4 {
    font-size: 18px;
    font-weight: bold;
}

.category-tag {
    display: inline-block;
    background: #f0edff;
    color: #6654b5;
    padding: 6px 10px;
    border-radius: 6px;
    font-size: 11px;
    margin: 8px 0 18px;
}

.problem-section {
    margin: 15px 0;
}

.problem-section label {
    color: #85899b;
    font-size: 12px;
    font-weight: bold;
}

.problem-section p {
    font-size: 14px;
    margin-top: 7px;
    line-height: 1.6;
}

.evidence-box {
    background: #f8f8fc;
    padding: 17px;
    border-radius: 9px;
    margin-top: 20px;
}

.evidence-heading {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    margin-bottom: 15px;
}

.evidence-heading span {
    color: #85899b;
}

.evidence-item {
    border-top: 1px solid #e8e8ef;
    padding-top: 13px;
}

.evidence-item p {
    font-size: 13px;
    font-style: italic;
}

.evidence-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    font-size: 11px;
    color: #85899b;
}

.empty-state {
    background: white;
    border-radius: 10px;
    padding: 35px;
    text-align: center;
    color: #85899b;
}

@media (max-width: 700px) {
    .problems-page {
        padding: 16px;
    }

    .page-heading {
        flex-direction: column;
        align-items: flex-start;
        gap: 12px;
    }

    .section-heading {
        flex-direction: column;
        gap: 7px;
    }
}
</style>
