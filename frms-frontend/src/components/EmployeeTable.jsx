function EmployeeTable() {
  const employees = [
    {
      id: 101,
      name: "Rahul Sharma",
      department: "Production",
      status: "Present",
    },
    {
      id: 102,
      name: "Priya Verma",
      department: "HR",
      status: "Present",
    },
    {
      id: 103,
      name: "Amit Kumar",
      department: "Maintenance",
      status: "Absent",
    },
    {
      id: 104,
      name: "Sneha Singh",
      department: "Quality",
      status: "Present",
    },
  ];

  return (
    <div className="bg-white rounded-xl shadow-md mt-8 p-6">
      <h2 className="text-xl font-bold mb-4">Recent Employees</h2>

      <table className="w-full border-collapse">
        <thead>
          <tr className="bg-gray-100">
            <th className="p-3 text-left">ID</th>
            <th className="p-3 text-left">Name</th>
            <th className="p-3 text-left">Department</th>
            <th className="p-3 text-left">Status</th>
          </tr>
        </thead>

        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id} className="border-b">
              <td className="p-3">{employee.id}</td>
              <td className="p-3">{employee.name}</td>
              <td className="p-3">{employee.department}</td>
              <td className="p-3">{employee.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default EmployeeTable;