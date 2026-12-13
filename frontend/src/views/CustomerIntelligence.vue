<template>
    <div class="customer-page">
        <div class="page-heading">
            <div>
                <h2>Customer Intelligence</h2>
                <p>Understand what your customers are saying.</p>
            </div>
            <span class="workspace-tag">EduSmart · EdTech</span>
        </div>

        <div class="upload-panel">
            <div>
                <h5>Upload Customer Feedback</h5>
                <p>Select a CSV file containing customer feedback.</p>
                <small>Required column: feedback | Maximum size: 5 MB</small>
            </div>

            <div class="upload-controls">
                <input type="file" class="form-control" accept=".csv,text/csv" @change="handleFileChange" />

                <button class="btn btn-primary" @click="uploadCSV" :disabled="!selectedFile || uploading">
                    {{ uploading ? 'Uploading...' : 'Upload CSV' }}
                </button>
            </div>

            <div v-if="uploadMessage" class="alert alert-success mt-3 mb-0">
                {{ uploadMessage }}
            </div>

            <div v-if="uploadError" class="alert alert-danger mt-3 mb-0">
                {{ uploadError }}
            </div>
        </div>

        <div class="summary-grid">
            <div class="summary-card">
                <span>Total Feedback</span>
                <h3>{{ feedback.length }}</h3>
            </div>
            <div class="summary-card">
                <span>Negative</span>
                <h3 class="negative">{{ countSentiment('Negative') }}</h3>
            </div>
            <div class="summary-card">
                <span>Positive</span>
                <h3 class="positive">{{ countSentiment('Positive') }}</h3>
            </div>
            <div class="summary-card">
                <span>Neutral</span>
                <h3>{{ countSentiment('Neutral') }}</h3>
            </div>
        </div>

        <div v-if="loading" class="alert alert-info">
            Loading customer feedback...
        </div>

        <div v-else-if="error" class="alert alert-danger">
            {{ error }}
            <button class="btn btn-sm btn-outline-danger ms-2" @click="fetchFeedback">
                Retry
            </button>
        </div>

        <template v-else>
            <div class="filter-panel">
                <input v-model="search" class="form-control search-input" placeholder="Search customer feedback..." />

                <select v-model="sentimentFilter" class="form-select">
                    <option value="All">All Sentiments</option>
                    <option value="Positive">Positive</option>
                    <option value="Negative">Negative</option>
                    <option value="Neutral">Neutral</option>
                </select>

                <select v-model="categoryFilter" class="form-select">
                    <option value="All">All Categories</option>
                    <option v-for="category in categories" :key="category" :value="category">
                        {{ category }}
                    </option>
                </select>
            </div>

            <div class="feedback-panel">
                <div class="panel-heading">
                    <h5>Customer Feedback</h5>

                    <div class="d-flex align-items-center gap-3">
                        <span>{{ filteredFeedback.length }} records</span>

                        <button class="btn btn-sm btn-outline-primary" @click="exportFeedback"
                            :disabled="filteredFeedback.length === 0">
                            Export CSV
                        </button>
                    </div>
                </div>

                <div v-if="filteredFeedback.length === 0" class="empty-state">
                    No feedback matches your filters.
                </div>

                <div v-for="item in filteredFeedback" :key="item.id" class="feedback-item">

                    <div class="feedback-main">
                        <p>{{ item.feedback_text }}</p>

                        <div class="feedback-meta">
                            <span>Rating: {{ item.rating ?? 'N/A' }}/5</span>
                            <span>Feedback ID: #{{ item.id }}</span>
                            <span>{{ item.category }}</span>
                        </div>
                    </div>

                    <div class="feedback-tags">
                        <span :class="['sentiment-tag', item.sentiment.toLowerCase()]">
                            {{ item.sentiment }}
                        </span>
                        <span class="category-tag">{{ item.category }}</span>
                    </div>
                </div>
            </div>
        </template>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const feedback = ref([])
const loading = ref(true)
const error = ref('')

const search = ref('')
const selectedFile = ref(null)
const uploading = ref(false)
const uploadMessage = ref('')
const uploadError = ref('')
const sentimentFilter = ref('All')
const categoryFilter = ref('All')

const categories = computed(() => {
    return [...new Set(feedback.value.map(item => item.category))]
        .filter(Boolean)
})

const filteredFeedback = computed(() => {
    return feedback.value.filter(item => {
        const matchesSearch = item.feedback_text
            .toLowerCase()
            .includes(search.value.toLowerCase())

        const matchesSentiment =
            sentimentFilter.value === 'All' ||
            item.sentiment === sentimentFilter.value

        const matchesCategory =
            categoryFilter.value === 'All' ||
            item.category === categoryFilter.value

        return matchesSearch && matchesSentiment && matchesCategory
    })
})
function exportFeedback() {
    const headers = [
        'Feedback ID',
        'Feedback',
        'Rating',
        'Sentiment',
        'Category',
        'Source',
        'Submitted At'
    ]

    const rows = filteredFeedback.value.map(item => [
        item.id,
        item.feedback_text,
        item.rating,
        item.sentiment,
        item.category,
        item.source,
        item.submitted_at
    ])

    const csvContent = [
        headers,
        ...rows
    ].map(row =>
        row.map(value =>
            `"${String(value ?? '').replace(/"/g, '""')}"`
        ).join(',')
    ).join('\n')

    const blob = new Blob([csvContent], {
        type: 'text/csv;charset=utf-8;'
    })

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = 'productos-customer-feedback.csv'
    link.click()

    URL.revokeObjectURL(url)
}

function countSentiment(sentiment) {
    return feedback.value.filter(
        item => item.sentiment === sentiment
    ).length
}

async function fetchFeedback() {
    loading.value = true
    error.value = ''

    try {
        const token = localStorage.getItem('token')

        const response = await axios.get(
            'http://127.0.0.1:5000/api/feedback',
            {
                params: { workspace_id: 1 },
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        feedback.value = response.data.feedback || []
    } catch (err) {
        error.value = err.response?.data?.error ||
            'Unable to load customer feedback.'
    } finally {
        loading.value = false
    }
}

function handleFileChange(event) {
    selectedFile.value = event.target.files[0] || null
    uploadMessage.value = ''
    uploadError.value = ''
}

async function uploadCSV() {
    if (!selectedFile.value || uploading.value) return

    const file = selectedFile.value

    uploadMessage.value = ''
    uploadError.value = ''

    if (!file.name.toLowerCase().endsWith('.csv')) {
        uploadError.value = 'Please select a CSV file.'
        return
    }

    if (file.size > 5 * 1024 * 1024) {
        uploadError.value = 'File size must not exceed 5 MB.'
        return
    }

    const formData = new FormData()
    formData.append('file', file)
    formData.append('workspace_id', '1')

    uploading.value = true

    try {
        const token = localStorage.getItem('token')

        const response = await axios.post(
            'http://127.0.0.1:5000/api/datasets/upload',
            formData,
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        uploadMessage.value =
            `${response.data.message}. ${response.data.dataset.row_count} records uploaded successfully.`

        selectedFile.value = null

        await fetchFeedback()

    } catch (err) {
        console.error('CSV Upload Error:', err)

        uploadError.value =
            err.response?.data?.error ||
            'Unable to upload CSV. Please try again.'

    } finally {
        uploading.value = false
    }
}


onMounted(fetchFeedback)
</script>

<style scoped>
.upload-panel {
    background: white;
    border: 1px solid #ececf2;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 22px;
}

.upload-panel h5 {
    font-weight: 700;
    margin-bottom: 6px;
}

.upload-panel p {
    color: #85899b;
    margin-bottom: 5px;
}

.upload-panel small {
    color: #85899b;
}

.upload-controls {
    display: flex;
    gap: 12px;
    margin-top: 15px;
    max-width: 650px;
}

.upload-controls input {
    flex: 1;
}

.customer-page {
    padding: 30px;
    max-width: 1400px;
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

.summary-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 22px;
}

.summary-card,
.feedback-panel {
    background: white;
    border: 1px solid #ececf2;
    border-radius: 12px;
    padding: 20px;
}

.summary-card span {
    color: #85899b;
    font-size: 13px;
}

.summary-card h3 {
    margin-top: 12px;
    font-weight: bold;
}

.negative {
    color: #df6464;
}

.positive {
    color: #20a477;
}

.filter-panel {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    gap: 12px;
    margin-bottom: 20px;
}

.feedback-panel {
    padding: 0;
}

.panel-heading {
    padding: 20px;
    display: flex;
    justify-content: space-between;
    border-bottom: 1px solid #eeeef3;
}

.panel-heading h5 {
    font-weight: bold;
    margin: 0;
}

.panel-heading span {
    color: #85899b;
    font-size: 13px;
}

.feedback-item {
    padding: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    border-bottom: 1px solid #eeeef3;
}

.feedback-main p {
    font-size: 14px;
    margin-bottom: 10px;
}

.feedback-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    font-size: 12px;
    color: #85899b;
}

.feedback-tags {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.sentiment-tag,
.category-tag {
    padding: 7px 10px;
    border-radius: 7px;
    font-size: 11px;
    white-space: nowrap;
}

.sentiment-tag.negative {
    background: #fff0f0;
}

.sentiment-tag.positive {
    background: #e9f8f1;
}

.sentiment-tag.neutral {
    background: #fff6e6;
    color: #a97927;
}

.category-tag {
    background: #f0edff;
    color: #6654b5;
}

.empty-state {
    padding: 35px;
    text-align: center;
    color: #85899b;
}

@media (max-width: 800px) {
    .summary-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .filter-panel {
        grid-template-columns: 1fr;
    }

    .feedback-item {
        align-items: flex-start;
        flex-direction: column;
    }
}
</style>
