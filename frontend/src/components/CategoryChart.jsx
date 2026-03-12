import { Bar } from 'react-chartjs-2'
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const COLORS = ['#6366f1', '#a855f7', '#06b6d4', '#10b981', '#f59e0b', '#f43f5e', '#ec4899', '#8b5cf6']

export default function CategoryChart({ data }) {
    const chartData = {
        labels: data.map(d => d.category),
        datasets: [
            {
                label: 'Revenue ($)',
                data: data.map(d => d.total_revenue),
                backgroundColor: data.map((_, i) => COLORS[i % COLORS.length] + 'cc'),
                borderColor: data.map((_, i) => COLORS[i % COLORS.length]),
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false,
            },
        ],
    }

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: 'rgba(17, 24, 39, 0.95)',
                titleColor: '#f1f5f9',
                bodyColor: '#94a3b8',
                borderColor: 'rgba(99, 102, 241, 0.3)',
                borderWidth: 1,
                cornerRadius: 10,
                padding: 12,
                displayColors: false,
                callbacks: {
                    afterLabel: ctx => {
                        const item = data[ctx.dataIndex]
                        return [
                            `Avg Order: $${item.avg_order_value.toFixed(2)}`,
                            `Orders: ${item.num_orders}`,
                        ]
                    },
                },
            },
        },
        scales: {
            x: {
                grid: { display: false },
                ticks: { color: '#64748b', font: { size: 12, family: 'Inter', weight: 500 } },
            },
            y: {
                grid: { color: 'rgba(255,255,255,0.04)' },
                ticks: {
                    color: '#64748b',
                    font: { size: 11, family: 'Inter' },
                    callback: v => `$${(v / 1000).toFixed(0)}k`,
                },
            },
        },
    }

    return (
        <div className="chart-container">
            <Bar data={chartData} options={options} />
        </div>
    )
}
