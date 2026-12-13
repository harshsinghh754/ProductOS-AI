<template>
    <div class="experiments-page">
        <div class="page-heading">
            <div>
                <h2>Experiment Lab</h2>
                <p>Design, track and measure product experiments.</p>
            </div>
            <span class="industry-tag">EduSmart · EdTech</span>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <small>Total Experiments</small>
                <h2>{{ experiments.length }}</h2>
            </div>
            <div class="stat-card">
                <small>Draft</small>
                <h2>{{ countStatus('Draft') }}</h2>
            </div>
            <div class="stat-card">
                <small>Running</small>
                <h2>{{ countStatus('Running') }}</h2>
            </div>
            <div class="stat-card">
                <small>Completed</small>
                <h2>{{ countStatus('Completed') }}</h2>
            </div>
        </div>

        <div class="panel">
            <div class="panel-heading">
                <h4>Create New Experiment</h4>
            </div>

            <form @submit.prevent="createExperiment">
                <div class="form-group">
                    <label>Experiment Title</label>
                    <input v-model="form.title" class="form-control" placeholder="e.g. Shorten Course Videos"
                        required />
                </div>

                <div class="form-group">
                    <label>Hypothesis</label>
                    <textarea v-model="form.hypothesis" class="form-control" placeholder="What do you expect to happen?"
                        required></textarea>
                </div>

                <div class="form-group">
                    <label>Success Metric</label>
                    <input v-model="form.success_metric" class="form-control" placeholder="e.g. Course completion rate"
                        required />
                </div>

                <div class="form-grid">
                    <div class="form-group">
                        <label>Baseline Value (%)</label>
                        <input v-model.number="form.baseline_value" type="number" min="0" class="form-control" />
                    </div>
                    <div class="form-group">
                        <label>Target Value (%)</label>
                        <input v-model.number="form.target_value" type="number" min="0" class="form-control" />
                    </div>
                </div>

                <div v-if="error" class="alert alert-danger">{{ error }}</div>
                <div v-if="success" class="alert alert-success">{{ success }}</div>

                <button class="btn btn-primary" type="submit" :disabled="saving">
                    {{ saving ? 'Saving...' : 'Create Experiment' }}
                </button>
            </form>
        </div>

        <div class="panel">
            <div class="panel-heading">
                <h4>Your Experiments</h4>
                <span>{{ experiments.length }} experiments</span>
            </div>

            <div v-if="loading">Loading experiments...</div>

            <div v-else-if="experiments.length === 0">
                No experiments created yet.
            </div>

            <div v-else class="experiment-list">
                <div v-for="experiment in experiments" :key="experiment.id" class="experiment-card">

                    <div class="experiment-top">
                        <h5>{{ experiment.title }}</h5>
                        <span class="status">{{ experiment.status }}</span>
                    </div>

                    <p>{{ experiment.hypothesis }}</p>

                    <div class="metric-info">
                        <div>
                            <small>Success Metric</small>
                            <strong>{{ experiment.success_metric }}</strong>
                        </div>
                        <div>
                            <small>Baseline</small>
                            <strong>{{ experiment.baseline_value ?? 'N/A' }}%</strong>
                        </div>
                        <div>
                            <small>Target</small>
                            <strong>{{ experiment.target_value ?? 'N/A' }}%</strong>
                        </div>
                        <div>
                            <small>Actual</small>
                            <strong>{{ experiment.actual_value ?? 'Pending' }}{{ experiment.actual_value !== null ? '%'
                                : '' }}</strong>
                        </div>
                        <!-- Update Experiment Status -->
                        <div class="mt-3">
                            <label class="form-label">Update Status</label>
                            <select class="form-select" :value="experiment.status"
                                @change="updateExperiment(experiment, $event.target.value)">
                                <option value="Draft">Draft</option>
                                <option value="Running">Running</option>
                                <option value="Completed">Completed</option>
                            </select>
                        </div>

                        <!-- Record Actual Result -->
                        <div class="mt-3">
                            <label class="form-label">Actual Result (%)</label>
                            <input type="number" class="form-control" v-model.number="experiment.actual_value"
                                placeholder="Enter actual result" min="0" />
                            <button class="btn btn-primary mt-2"
                                @click="updateExperiment(experiment, experiment.status)">
                                Save Result
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_URL = 'http://127.0.0.1:5000'
const experiments = ref([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const success = ref('')

const form = ref({
    title: '',
    hypothesis: '',
    success_metric: '',
    baseline_value: 0,
    target_value: 0
})

function getHeaders() {
    const token = localStorage.getItem('token')
    return { Authorization: `Bearer ${token}` }
}

function countStatus(status) {
    return experiments.value.filter(item => item.status === status).length
}

async function fetchExperiments() {
    loading.value = true
    error.value = ''

    try {
        const response = await axios.get(
            `${API_URL}/api/experiments`,
            {
                params: { workspace_id: 1 },
                headers: getHeaders()
            }
        )
        experiments.value = response.data.experiments
    } catch (err) {
        error.value = err.response?.data?.error || 'Unable to load experiments.'
    } finally {
        loading.value = false
    }
}

async function createExperiment() {
    saving.value = true
    error.value = ''
    success.value = ''

    try {
        await axios.post(
            `${API_URL}/api/experiments`,
            {
                ...form.value,
                workspace_id: 1
            },
            { headers: getHeaders() }
        )

        success.value = 'Experiment created successfully!'

        form.value = {
            title: '',
            hypothesis: '',
            success_metric: '',
            baseline_value: 0,
            target_value: 0
        }

        await fetchExperiments()
    } catch (err) {
        error.value = err.response?.data?.error || 'Unable to create experiment.'
    } finally {
        saving.value = false
    }
}

onMounted(fetchExperiments)
const updateExperiment = async (experiment, newStatus) => {
    try {
        const token = localStorage.getItem('token')

        await axios.put(
            `http://127.0.0.1:5000/api/experiments/${experiment.id}`,
            {
                status: newStatus,
                actual_value: experiment.actual_value
            },
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        await fetchExperiments()
        alert('Experiment updated successfully!')
    } catch (error) {
        console.error('Error updating experiment:', error)
        alert('Could not update experiment.')
    }
}
</script>

<style scoped>
.experiments-page {
    padding: 28px;
}

.page-heading,
.panel-heading,
.experiment-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
}

.page-heading {
    margin-bottom: 28px;
}

.page-heading p {
    color: #8990a7;
}

.industry-tag {
    background: #f0ebff;
    color: #7460c9;
    padding: 12px 18px;
    border-radius: 25px;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 18px;
    margin-bottom: 25px;
}

.stat-card,
.panel {
    background: white;
    border: 1px solid #e8e9f0;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 22px;
}

.stat-card small,
.metric-info small {
    display: block;
    color: #8990a7;
}

.stat-card h2 {
    margin-top: 12px;
    font-weight: 700;
}

.panel-heading {
    margin-bottom: 22px;
}

.form-group {
    margin-bottom: 18px;
}

.form-group label {
    display: block;
    font-weight: 600;
    margin-bottom: 8px;
}

.form-grid,
.metric-info {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
}

.experiment-card {
    border: 1px solid #ececf2;
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 15px;
}

.experiment-card p {
    color: #788098;
    margin: 14px 0;
}

.status {
    background: #f0ebff;
    color: #7460c9;
    padding: 7px 13px;
    border-radius: 20px;
    font-size: 13px;
}

.metric-info {
    grid-template-columns: repeat(4, 1fr);
    padding-top: 15px;
    border-top: 1px solid #eee;
}

.metric-info strong {
    display: block;
    margin-top: 7px;
}

@media (max-width: 800px) {
    .stats-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .metric-info {
        grid-template-columns: repeat(2, 1fr);
    }
}
</style>
