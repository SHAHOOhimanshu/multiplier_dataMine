export default function TopCustomersTable({ data }) {
    return (
        <table className="data-table">
            <thead>
                <tr>
                    <th>#</th>
                    <th>Customer</th>
                    <th style={{ textAlign: 'right' }}>Total Spent</th>
                </tr>
            </thead>
            <tbody>
                {data.map((row, i) => (
                    <tr key={row.customer_id}>
                        <td>
                            <span className={`rank-badge ${i < 3 ? 'top-3' : ''}`}>
                                {i + 1}
                            </span>
                        </td>
                        <td>{row.name}</td>
                        <td className="amount" style={{ textAlign: 'right' }}>
                            ${row.total_spent.toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </td>
                    </tr>
                ))}
            </tbody>
        </table>
    )
}
