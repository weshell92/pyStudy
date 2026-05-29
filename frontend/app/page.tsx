import NavBar from "../components/NavBar";

const cards = ["零基础路线", "就业路线", "Web 方向", "数据分析方向", "AI 方向"];

export default function HomePage() {
  return (
    <main>
      <NavBar />
      <section style={{ padding: 24 }}>
        <h1>Python 学习网站（MVP）</h1>
        <p>路线驱动 + 练习驱动 + 项目驱动</p>
        <button style={{ padding: "8px 12px", borderRadius: 6 }}>立即测评</button>
      </section>
      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(200px,1fr))", gap: 12, padding: 24 }}>
        {cards.map((c) => (
          <article key={c} style={{ background: "#fff", padding: 16, borderRadius: 8 }}>
            <h3>{c}</h3>
            <p>查看推荐学习路径与下一步任务。</p>
          </article>
        ))}
      </section>
    </main>
  );
}
