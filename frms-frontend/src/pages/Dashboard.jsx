import DashboardCard from "../components/DashboardCard";
import EmployeeTable from "../components/EmployeeTable";

function Dashboard() {
  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">
        Dashboard
      </h1>

      <div className="grid grid-cols-4 gap-6">
        <DashboardCard
          title="Total Employees"
          value="250"
          color="border-blue-500"
        />

        <DashboardCard
          title="Present"
          value="220"
          color="border-green-500"
        />

        <DashboardCard
          title="Absent"
          value="30"
          color="border-red-500"
        />

        <DashboardCard
          title="Contractors"
          value="15"
          color="border-yellow-500"
        />
      </div>

      {/* Employee Table */}
      <EmployeeTable />
    </div>
  );
}

export default Dashboard;