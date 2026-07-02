function Navbar() {
  return (
    <div className="bg-white shadow-md h-16 flex items-center justify-between px-6">
      <h1 className="text-2xl font-bold text-gray-800">
        FRMS Dashboard
      </h1>

      <div className="flex items-center gap-4">
        <button className="bg-blue-600 text-white px-4 py-2 rounded-lg">
          Notifications
        </button>

        <div className="w-10 h-10 rounded-full bg-gray-300 flex items-center justify-center font-bold">
          N
        </div>
      </div>
    </div>
  );
}

export default Navbar;