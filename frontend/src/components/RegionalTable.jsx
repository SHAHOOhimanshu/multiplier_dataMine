export default function RegionalTable({ data }) {
    const maxRevenue = Math.max(...data.map(d => d.total_revenue))

    return (
        <table className="data-table">
            <thead>
                <tr>
                    <th>Region</th>
                    <th style={{ textAlign: 'right' }}>Customers</th>
                    <th style={{ textAlign: 'right' }}>Orders</th>
                    <th style={{ textAlign: 'right' }}>Revenue</th>
                    <th style={{ width: '30%' }}>Share</th>
                </tr>
            </thead>
            <tbody>
                {data.map(row => {
                    const pct = maxRevenue > 0 ? (row.total_revenue / maxRevenue) * 100 : 0
                    return (
                        <tr key={row.region}>
                            <td>{row.region}</td>
                            <td style={{ textAlign: 'right' }}>{row.num_customers.toLocaleString()}</td>
                            <td style={{ textAlign: 'right' }}>{row.num_orders.toLocaleString()}</td>
                            <td className="amount" style={{ textAlign: 'right' }}>
                                ${row.total_revenue.toLocaleString(undefined, { minimumFractionDigits: 2 })}
                            </td>
                            <td>
                                <div style={{
                                    height: '8px',
                                    borderRadius: '4px',
                                    background: 'rgba(255,255,255,0.06)',
                                    overflow: 'hidden',
                                }}>
                                    <div style={{
                                        height: '100%',
                                        width: `${pct}%`,
                                        borderRadius: '4px',
                                        background: 'linear-gradient(90deg, #10b981, #06b6d4)',
                                        transition: 'width 0.6s ease',
                                    }} />
                                </div>
                            </td>
                        </tr>
                    )
                })}
            </tbody>
        </table>
    )
}
