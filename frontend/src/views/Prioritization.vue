
<template>
  <div class="container-fluid py-4">

    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2 class="fw-bold">Feature Prioritisation</h2>
        <p class="text-muted">
          Decide what to build next using the RICE framework.
        </p>
      </div>
      <span class="badge bg-primary-subtle text-primary p-3">
        EduSmart · EdTech
      </span>
    </div>

    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div class="row g-4">

      <!-- Add Feature Form -->
      <div class="col-lg-4">
        <div class="card border-0 shadow-sm p-3">
          <h5 class="fw-bold mb-3">Add a Feature</h5>

          <form @submit.prevent="addFeature">

            <div class="mb-3">
              <label class="form-label">Feature Name</label>
              <input
                v-model.trim="form.name"
                class="form-control"
                placeholder="e.g. Improve course navigation"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Reach (users)</label>
              <input
                v-model.number="form.reach"
                type="number"
                min="0"
                class="form-control"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Impact (0 to 3)</label>
              <select v-model.number="form.impact" class="form-select">
                <option :value="0.25">0.25 - Minimal</option>
                <option :value="0.5">0.5 - Low</option>
                <option :value="1">1 - Medium</option>
                <option :value="2">2 - High</option>
                <option :value="3">3 - Massive</option>
              </select>
            </div>

            <div class="mb-3">
              <label class="form-label">Confidence (%)</label>
              <input
                v-model.number="form.confidence"
                type="number"
                min="0"
                max="100"
                class="form-control"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Effort (person-months)</label>
              <input
                v-model.number="form.effort"
                type="number"
                min="0.1"
                step="0.1"
                class="form-control"
                required
              />
            </div>

            <button
              type="submit"
              class="btn btn-primary w-100"
              :disabled="saving"
            >
              {{ saving ? 'Saving...' : 'Calculate & Prioritise' }}
            </button>

          </form>
        </div>
      </div>

      <!-- Feature Ranking -->
      <div class="col-lg-8">
        <div class="card border-0 shadow-sm p-3">

          <div class="d-flex justify-content-between mb-3">
            <h5 class="fw-bold">Priority Ranking</h5>
            <span class="text-muted">
              {{ features.length }} features
            </span>
          </div>

          <div v-if="loading" class="alert alert-info">
            Loading features...
          </div>

          <div v-else-if="features.length === 0"
               class="alert alert-light">
            No features added yet. Add your first feature.
          </div>

          <div v-else class="table-responsive">
            <table class="table align-middle">
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Feature</th>
                  <th>Reach</th>
                  <th>Impact</th>
                  <th>Confidence</th>
                  <th>Effort</th>
                  <th>RICE</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="feature in features" :key="feature.id">
                  <td>
                    <span class="badge bg-primary">
                      #{{ feature.priority_rank }}
                    </span>
                  </td>
                  <td class="fw-semibold">{{ feature.name }}</td>
                  <td>{{ feature.reach }}</td>
                  <td>{{ feature.impact }}</td>
                  <td>{{ feature.confidence }}%</td>
                  <td>{{ feature.effort }}</td>
                  <td class="fw-bold text-success">
                    {{ feature.rice_score }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

        </div>
      </div>

    </div>

    <div class="card border-0 shadow-sm p-3 mt-4">
      <h6 class="fw-bold">How RICE works</h6>
      <p class="text-muted mb-1">
        RICE = (Reach × Impact × Confidence) ÷ Effort
      </p>
      <small class="text-muted">
        Higher scores indicate higher estimated priority.
        Estimates should be reviewed and validated by the product team.
      </small>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_URL = 'http://127.0.0.1:5000'
const WORKSPACE_ID = 1

const features = ref([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const form = ref({
  name: '',
  reach: 100,
  impact: 1,
  confidence: 80,
  effort: 2
})

async function fetchFeatures() {
  loading.value = true
  error.value = ''

  try {
    const token = localStorage.getItem('token')

    const response = await axios.get(
      `${API_URL}/api/features`,
      {
        params: { workspace_id: WORKSPACE_ID },
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    features.value = response.data.features

  } catch (err) {
    error.value =
      err.response?.data?.error ||
      'Unable to load features.'
  } finally {
    loading.value = false
  }
}

async function addFeature() {
  error.value = ''

  if (
    !form.value.name ||
    form.value.reach < 0 ||
    form.value.confidence < 0 ||
    form.value.confidence > 100 ||
    form.value.effort <= 0
  ) {
    error.value = 'Please enter valid feature details.'
    return
  }

  saving.value = true

  try {
    const token = localStorage.getItem('token')

    await axios.post(
      `${API_URL}/api/features`,
      {
        workspace_id: WORKSPACE_ID,
        features: [form.value]
      },
      {
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    form.value = {
      name: '',
      reach: 100,
      impact: 1,
      confidence: 80,
      effort: 2
    }

    await fetchFeatures()

  } catch (err) {
    error.value =
      err.response?.data?.error ||
      'Unable to save feature.'
  } finally {
    saving.value = false
  }
}

onMounted(fetchFeatures)
</script>
