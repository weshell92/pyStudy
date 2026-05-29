export default function NavBar() {
  return (
    <nav style={{ display: "flex", gap: 16, padding: 16, background: "#0f172a", color: "#fff" }}>
      <strong>PyStudy</strong>
      <span>学习路径</span>
      <span>课程</span>
      <span>练习</span>
      <span>项目</span>
      <span>社区</span>
      <span>个人中心</span>
    </nav>
  );
}
