import { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';

export default function App() {
  const [budget, setBudget] = useState('');
  const [type, setType] = useState('Gaming');
  const [phones, setPhones] = useState([]);
  const [selected, setSelected] = useState(null);
  const [history, setHistory] = useState([]);

  const handleSearch = async (e) => {
    e.preventDefault();
    const res = await fetch('http://127.0.0.1:5000/filter', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ budget, type, specs: {} }),
    });
    const data = await res.json();
    setPhones(data);
  };

  const fetchHistory = async (name) => {
    const res = await fetch(`http://127.0.0.1:5000/price_history/${name}`);
    const data = await res.json();
    setSelected(name);
    setHistory(data);
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white p-8">
      <h1 className="text-3xl font-bold mb-6 text-center">📱 Smartphone Finder & Price Tracker</h1>

      <form onSubmit={handleSearch} className="flex flex-wrap gap-4 justify-center mb-8">
        <input
          type="number"
          placeholder="Max Budget (₹)"
          value={budget}
          onChange={(e) => setBudget(e.target.value)}
          className="p-2 rounded-lg text-black"
        />
        <select
          value={type}
          onChange={(e) => setType(e.target.value)}
          className="p-2 rounded-lg text-black"
        >
          <option>Gaming</option>
          <option>Camera</option>
          <option>Flagship</option>
          <option>Budget</option>
        </select>
        <button type="submit" className="bg-blue-600 px-4 py-2 rounded-lg">
          Search
        </button>
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {phones.map((p, i) => (
          <div
            key={i}
            onClick={() => fetchHistory(p.Name)}
            className="cursor-pointer p-4 bg-gray-800 rounded-lg hover:bg-gray-700"
          >
            <h2 className="text-lg font-semibold">{p.Name}</h2>
            <p>₹{p.Price} | {p.Brand}</p>
            <p>{p.RAM}GB RAM | {p.Battery}mAh | {p.Camera}MP</p>
          </div>
        ))}
      </div>

      {selected && history.length > 0 && (
        <div className="mt-12">
          <h2 className="text-2xl mb-4 text-center">Price History for {selected}</h2>
          <div className="flex justify-center">
            <LineChart width={600} height={300} data={history}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="price" stroke="#82ca9d" />
            </LineChart>
          </div>
        </div>
      )}
    </div>
  );
}
