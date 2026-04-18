import React from 'react'

export default function OrderBook({ symbol, book }) {
  const bids = book?.bids || []
  const asks = book?.asks || []
  const maxRows = 8

  return (
    <div style={styles.card}>
      <h3 style={styles.heading}>{symbol}</h3>
      <div style={styles.bookContainer}>
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={{ ...styles.th, textAlign: 'right' }}>Bid Qty</th>
              <th style={{ ...styles.th, textAlign: 'right' }}>Bid Price</th>
              <th style={{ ...styles.th, textAlign: 'left' }}>Ask Price</th>
              <th style={{ ...styles.th, textAlign: 'left' }}>Ask Qty</th>
            </tr>
          </thead>
          <tbody>
            {Array.from({ length: maxRows }).map((_, i) => {
              const bid = bids[i]
              const ask = asks[i]
              return (
                <tr key={i}>
                  <td style={{ ...styles.td, textAlign: 'right', color: '#3fb950' }}>
                    {bid ? bid.qty.toLocaleString() : ''}
                  </td>
                  <td style={{ ...styles.td, textAlign: 'right', color: '#3fb950', fontWeight: 600 }}>
                    {bid ? bid.price.toLocaleString() : ''}
                  </td>
                  <td style={{ ...styles.td, textAlign: 'left', color: '#f85149', fontWeight: 600 }}>
                    {ask ? ask.price.toLocaleString() : ''}
                  </td>
                  <td style={{ ...styles.td, textAlign: 'left', color: '#f85149' }}>
                    {ask ? ask.qty.toLocaleString() : ''}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <div style={styles.spread}>
        Spread: {bids[0] && asks[0]
          ? (asks[0].price - bids[0].price).toLocaleString()
          : '—'}
      </div>
    </div>
  )
}

const styles = {
  card: {
    background: '#161b22',
    border: '1px solid #30363d',
    borderRadius: 8,
    padding: 16,
    flex: 1,
    minWidth: 0,
  },
  heading: { margin: '0 0 10px', color: '#58a6ff', fontSize: 16, textAlign: 'center' },
  bookContainer: { overflow: 'auto' },
  table: { width: '100%', borderCollapse: 'collapse', fontSize: 13 },
  th: { padding: '4px 6px', borderBottom: '1px solid #30363d', color: '#8b949e', fontWeight: 500, fontSize: 12 },
  td: { padding: '3px 6px', borderBottom: '1px solid #21262d', fontFamily: 'monospace', fontSize: 13 },
  spread: { marginTop: 8, fontSize: 12, color: '#8b949e', textAlign: 'center' },
}
