<template>
    <div class="container-fluid p-4">
        <div class="mb-4">
            <h2>AI Product Copilot</h2>
            <p class="text-muted">
                Turn customer feedback into actionable product insights.
            </p>
        </div>

        <div v-if="loading" class="text-center p-5">
            Loading product insights...
        </div>

        <div v-else-if="error" class="alert alert-danger">
            {{ error }}
            <button class="btn btn-sm btn-outline-danger ms-3" @click="fetchInsights">
                Retry
            </button>
        </div>

        <div v-else-if="insights">
            <!-- Summary -->
            <div class="card shadow-sm border-0 mb-4">
                <div class="card-body">
                    <h5>Product Insights Summary</h5>
                    <p class="mb-0">{{ insights.summary }}</p>
                </div>
            </div>

            <!-- KPI Cards -->
            <div class="row g-3 mb-4">
                <div class="col-md-3">
                    <div class="card shadow-sm border-0 h-100">
                        <div class="card-body">
                            <small class="text-muted">Total Feedback</small>
                            <h2>{{ insights.total_feedback }}</h2>
                        </div>
                    </div>
                </div>

                <div class="col-md-3">
                    <div class="card shadow-sm border-0 h-100">
                        <div class="card-body">
                            <small class="text-muted">Positive</small>
                            <h2 class="text-success">
                                {{ insights.sentiment_breakdown.Positive || 0 }}
                            </h2>
                        </div>
                    </div>
                </div>

                <div class="col-md-3">
                    <div class="card shadow-sm border-0 h-100">
                        <div class="card-body">
                            <small class="text-muted">Negative</small>
                            <h2 class="text-danger">
                                {{ insights.sentiment_breakdown.Negative || 0 }}
                            </h2>
                        </div>
                    </div>
                </div>

                <div class="col-md-3">
                    <div class="card shadow-sm border-0 h-100">
                        <div class="card-body">
                            <small class="text-muted">Neutral</small>
                            <h2 class="text-secondary">
                                {{ insights.sentiment_breakdown.Neutral || 0 }}
                            </h2>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Top Categories -->
            <div class="card shadow-sm border-0 mb-4">
                <div class="card-body">
                    <h5 class="mb-3">Top Customer Feedback Categories</h5>

                    <div v-for="item in insights.top_categories" :key="item.category" class="mb-3">
                        <div class="d-flex justify-content-between">
                            <strong>{{ item.category }}</strong>
                            <span>{{ item.count }} feedback records</span>
                        </div>

                        <div class="progress mt-2" style="height: 9px;">
                            <div class="progress-bar" :style="{
                                width: (item.count / insights.total_feedback * 100) + '%'
                            }"></div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Recommendations -->
            <div class="card shadow-sm border-0">
                <div class="card-body">
                    <h5 class="mb-3">Product Recommendations</h5>

                    <div v-for="(item, index) in insights.recommendations" :key="item.category"
                        class="border rounded p-3 mb-3">
                        <div class="d-flex justify-content-between mb-2">
                            <strong>{{ index + 1 }}. {{ item.category }}</strong>
                            <span class="badge bg-primary">
                                {{ item.feedback_count }} records
                            </span>
                        </div>

                        <p class="mb-0">{{ item.recommendation }}</p>
                    </div>

                    <p class="text-muted small mb-0">
                        These recommendations are rule-based suggestions and should be
                        validated against customer evidence before making product decisions.
                    </p>
                </div>

                <!-- AI Copilot Chat -->
                <div class="card shadow-sm border-0 mt-4">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div>
                                <h5 class="mb-1">AI Product Assistant</h5>
                                <small class="text-muted">
                                    Ask questions about your customer feedback and product strategy.
                                </small>
                            </div>
                            <span class="badge bg-success">Local AI</span>
                        </div>

                        <!-- Chat Messages -->
                        <div class="chat-box border rounded p-3 mb-3"
                            style="min-height: 250px; max-height: 400px; overflow-y: auto;">
                            <div v-if="chatMessages.length === 0" class="text-center text-muted py-5">
                                <h6>Welcome to ProductOS AI!</h6>
                                <p class="mb-0">
                                    Ask me about customer problems, feature priorities or product improvements.
                                </p>
                            </div>

                            <div v-for="(message, index) in chatMessages" :key="index" class="mb-3">
                                <div :class="message.role === 'user'
                                    ? 'text-end'
                                    : 'text-start'">
                                    <div class="d-inline-block rounded p-3 text-start" :class="message.role === 'user'
                                        ? 'bg-primary text-white'
                                        : 'bg-light text-dark'" style="max-width: 85%; white-space: pre-wrap;">
                                        <strong class="d-block small mb-1">
                                            {{ message.role === 'user' ? 'You' : 'ProductOS AI' }}
                                        </strong>
                                        {{ message.content }}
                                    </div>
                                </div>
                            </div>

                            <div v-if="chatLoading" class="text-muted small">
                                ProductOS AI is thinking...
                            </div>
                        </div>

                        <!-- Suggested Questions -->
                        <div class="mb-3">
                            <small class="text-muted d-block mb-2">Try asking:</small>

                            <button class="btn btn-sm btn-outline-primary me-2 mb-2"
                                @click="chatQuestion = 'What is the biggest problem customers are facing?'">
                                Biggest customer problem
                            </button>

                            <button class="btn btn-sm btn-outline-primary me-2 mb-2"
                                @click="chatQuestion = 'Which product improvement should we prioritise first?'">
                                Product priorities
                            </button>

                            <button class="btn btn-sm btn-outline-primary mb-2"
                                @click="chatQuestion = 'Suggest an experiment to improve customer satisfaction.'">
                                Suggest an experiment
                            </button>
                        </div>

                        <!-- Message Input -->
                        <form @submit.prevent="sendChat">
                            <div class="input-group">
                                <input v-model="chatQuestion" type="text" class="form-control"
                                    placeholder="Ask ProductOS AI something..." :disabled="chatLoading" />

                                <button type="submit" class="btn btn-primary"
                                    :disabled="chatLoading || !chatQuestion.trim()">
                                    {{ chatLoading ? 'Thinking...' : 'Send' }}
                                </button>
                            </div>
                        </form>

                        <small class="text-muted mt-2 d-block">
                            Powered by Llama 3.2 running locally through Ollama.
                        </small>
                    </div>
                </div>

            </div>
        </div>
    </div>
</template>


<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const insights = ref(null)
const loading = ref(false)
const error = ref('')
const chatQuestion = ref('')
const chatMessages = ref([])
const chatLoading = ref(false)

// Load product insights
const fetchInsights = async () => {
    loading.value = true
    error.value = ''

    try {
        const token = localStorage.getItem('token')

        const response = await axios.get(
            'http://127.0.0.1:5000/api/copilot/insights?workspace_id=1',
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        insights.value = response.data

    } catch (err) {
        console.error('Copilot error:', err)
        error.value = 'Unable to load product insights. Please try again.'

    } finally {
        loading.value = false
    }
}

// Load previously saved chat messages
const fetchChatHistory = async () => {
    try {
        const token = localStorage.getItem('token')

        const response = await axios.get(
            'http://127.0.0.1:5000/api/copilot/history?workspace_id=1',
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        chatMessages.value = response.data.history

    } catch (err) {
        console.error('Chat history error:', err)
    }
}

// Send a new message to AI
const sendChat = async () => {
    const question = chatQuestion.value.trim()

    if (!question || chatLoading.value) return

    chatMessages.value.push({
        role: 'user',
        content: question
    })

    chatQuestion.value = ''
    chatLoading.value = true

    try {
        const token = localStorage.getItem('token')

        const response = await axios.post(
            'http://127.0.0.1:5000/api/copilot/chat',
            {
                workspace_id: 1,
                question: question
            },
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        )

        chatMessages.value.push({
            role: 'assistant',
            content: response.data.answer
        })

    } catch (err) {
        console.error('AI Chat Error:', err)

        chatMessages.value.push({
            role: 'assistant',
            content: 'Unable to generate a response. Please check that Flask and Ollama are running and try again.'
        })

    } finally {
        chatLoading.value = false
    }
}

// Load everything when the page opens
onMounted(() => {
    fetchInsights()
    fetchChatHistory()
})
</script>
