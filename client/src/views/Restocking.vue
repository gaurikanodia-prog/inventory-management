<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card budget-card">
      <div class="budget-row">
        <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
        <span class="budget-value">{{ formatCurrency(budget, currentCurrency) }}</span>
      </div>
      <input
        id="budget-slider"
        v-model.number="budget"
        class="budget-slider"
        type="range"
        :min="BUDGET_MIN"
        :max="BUDGET_MAX"
        :step="BUDGET_STEP"
        :aria-valuetext="formatCurrency(budget, currentCurrency)"
      />
      <div class="budget-scale">
        <span>{{ formatCurrency(BUDGET_MIN, currentCurrency) }}</span>
        <span>{{ formatCurrency(BUDGET_MAX, currentCurrency) }}</span>
      </div>
      <p class="budget-hint">{{ t('restocking.budgetHint') }}</p>
    </div>

    <div class="stats-grid">
      <div class="stat-card info">
        <div class="stat-label">{{ t('restocking.recommendedTotal') }}</div>
        <div class="stat-value">{{ formatCurrency(recommendation.total_cost, currentCurrency) }}</div>
      </div>
      <div class="stat-card success">
        <div class="stat-label">{{ t('restocking.remainingBudget') }}</div>
        <div class="stat-value">{{ formatCurrency(recommendation.remaining_budget, currentCurrency) }}</div>
      </div>
      <div class="stat-card warning">
        <div class="stat-label">{{ t('restocking.leadTime') }}</div>
        <div class="stat-value">{{ t('restocking.days', { days: recommendation.lead_time_days }) }}</div>
      </div>
    </div>

    <div v-if="confirmation" class="confirmation" role="status">
      <span>{{ t('restocking.orderPlaced', { number: confirmation.order_number, days: confirmation.lead_time_days }) }}</span>
      <router-link to="/orders" class="confirmation-link">{{ t('restocking.viewOrders') }}</router-link>
    </div>
    <div v-if="submitError" class="error">{{ submitError }}</div>

    <div class="card">
      <div class="card-header">
        <h3 class="card-title">{{ t('restocking.recommendations') }} ({{ recommendation.lines.length }})</h3>
        <button
          class="place-order-btn"
          type="button"
          :disabled="!canPlaceOrder"
          @click="placeOrder"
        >
          {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
        </button>
      </div>

      <div v-if="loading && !hasLoaded" class="loading">{{ t('common.loading') }}</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <div v-else-if="recommendation.lines.length === 0" class="empty">{{ t('restocking.noRecommendations') }}</div>
      <div v-else class="table-container" :class="{ stale: loading }">
        <table>
          <thead>
            <tr>
              <th>{{ t('restocking.table.product') }}</th>
              <th class="num">{{ t('restocking.table.shortfall') }}</th>
              <th class="num">{{ t('restocking.table.quantity') }}</th>
              <th class="num">{{ t('restocking.table.unitCost') }}</th>
              <th class="num">{{ t('restocking.table.lineTotal') }}</th>
              <th class="num">{{ t('restocking.table.leadTime') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="line in recommendation.lines" :key="line.sku">
              <td>
                <div class="product-name">{{ translateProductName(line.name) }}</div>
                <div class="product-sku">{{ line.sku }}</div>
              </td>
              <td class="num">{{ formatShortfall(line.shortfall) }}</td>
              <td class="num">
                {{ line.quantity.toLocaleString() }}
                <span v-if="line.partial" class="badge warning partial-badge">{{ t('restocking.partial') }}</span>
              </td>
              <td class="num">{{ formatCurrencyWithDecimals(line.unit_cost, currentCurrency, 2) }}</td>
              <td class="num"><strong>{{ formatCurrency(line.line_total, currentCurrency) }}</strong></td>
              <td class="num">{{ t('restocking.days', { days: line.lead_time_days }) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

// Budget is always held in USD (the API's currency); only display is localized.
// The max sits just above the full forecast cost (~$99.3K) so every item fits at the top.
const BUDGET_MIN = 0
const BUDGET_MAX = 100000
const BUDGET_STEP = 1000
const BUDGET_DEFAULT = 25000
// Wait for the slider to settle before asking the server, so dragging doesn't flood the API
const DEBOUNCE_MS = 250

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    const budget = ref(BUDGET_DEFAULT)
    const recommendation = ref({ lines: [], total_cost: 0, remaining_budget: BUDGET_DEFAULT, lead_time_days: 0 })
    const loading = ref(true)
    const hasLoaded = ref(false)
    const error = ref(null)
    const submitting = ref(false)
    const submitError = ref(null)
    const confirmation = ref(null)

    let debounceTimer = null
    // Slider moves can fire overlapping requests; only the newest response may win
    let latestRequestId = 0

    const loadRecommendations = async () => {
      const requestId = ++latestRequestId
      const requestedBudget = budget.value
      try {
        loading.value = true
        error.value = null
        const data = await api.getRestockRecommendations(requestedBudget)
        if (requestId === latestRequestId) {
          recommendation.value = data
          hasLoaded.value = true
        }
      } catch (err) {
        if (requestId === latestRequestId) {
          error.value = 'Failed to load recommendations: ' + err.message
        }
      } finally {
        if (requestId === latestRequestId) {
          loading.value = false
        }
      }
    }

    watch(budget, () => {
      // A new budget makes any earlier confirmation or error irrelevant
      confirmation.value = null
      submitError.value = null
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(loadRecommendations, DEBOUNCE_MS)
    })

    // Only allow ordering once the shown lines match the current slider value,
    // so a user can't submit a recommendation computed for an older budget
    const canPlaceOrder = computed(() => {
      return !submitting.value &&
        !loading.value &&
        recommendation.value.lines.length > 0 &&
        recommendation.value.budget === budget.value
    })

    const placeOrder = async () => {
      if (!canPlaceOrder.value) return
      try {
        submitting.value = true
        submitError.value = null
        confirmation.value = await api.createRestockOrder({
          budget: budget.value,
          // Send only SKU and quantity; the server prices the order from its own data
          items: recommendation.value.lines.map(line => ({ sku: line.sku, quantity: line.quantity }))
        })
      } catch (err) {
        const detail = err.response?.data?.detail
        submitError.value = 'Failed to place order: ' + (typeof detail === 'string' ? detail : err.message)
      } finally {
        submitting.value = false
      }
    }

    const formatShortfall = (value) => (value > 0 ? `+${value.toLocaleString()}` : value.toLocaleString())

    onMounted(loadRecommendations)
    onBeforeUnmount(() => clearTimeout(debounceTimer))

    return {
      t,
      currentCurrency,
      translateProductName,
      formatCurrency,
      formatCurrencyWithDecimals,
      formatShortfall,
      BUDGET_MIN,
      BUDGET_MAX,
      BUDGET_STEP,
      budget,
      recommendation,
      loading,
      hasLoaded,
      error,
      submitting,
      submitError,
      confirmation,
      canPlaceOrder,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: var(--space-6);
}

.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.75rem;
}

.budget-label {
  font-size: var(--text-xs);
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.budget-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
  font-variant-numeric: tabular-nums;
}

.budget-slider {
  width: 100%;
  accent-color: var(--color-primary);
  cursor: pointer;
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: #94a3b8;
  margin-top: 0.25rem;
}

.budget-hint {
  margin-top: 0.75rem;
  font-size: 0.875rem;
  color: #64748b;
}

.place-order-btn {
  height: var(--control-height);
  background: var(--color-primary);
  color: var(--color-on-primary);
  border: none;
  border-radius: var(--radius-md);
  padding: 0 var(--space-4);
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  white-space: nowrap;
  cursor: pointer;
  box-shadow: var(--shadow-xs);
  transition: background-color var(--duration-fast) ease, opacity var(--duration-fast) ease;
}

.place-order-btn:hover:not(:disabled) {
  background: var(--color-primary-hover);
}

.place-order-btn:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.place-order-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.confirmation {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #166534;
  border-radius: var(--radius-md);
  padding: var(--space-3) var(--space-4);
  margin-bottom: var(--space-6);
  font-size: var(--text-base);
}

.confirmation-link {
  color: #166534;
  font-weight: 600;
  white-space: nowrap;
}

.error {
  margin: 0 0 var(--space-6);
}

.empty {
  padding: var(--space-8);
  text-align: center;
  color: var(--color-text-muted);
}

.table-container.stale {
  opacity: 0.6;
  transition: opacity 0.15s ease;
}

th.num,
td.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.product-name {
  font-weight: 500;
  color: #0f172a;
}

.product-sku {
  font-size: 0.75rem;
  color: #94a3b8;
}

.partial-badge {
  margin-left: var(--space-1);
}
</style>
