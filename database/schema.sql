-- ==========================================================
-- AI-Powered Flexi Resource Management System (FRMS)
-- Maruti Suzuki India Limited (MSIL)
-- Normalized Relational Database Schema (MySQL 8.0+ / MariaDB)
-- ==========================================================

CREATE DATABASE IF NOT EXISTS `frms_db` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `frms_db`;

-- 1. Users Table (Role-Based Access Control)
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(80) NOT NULL UNIQUE,
    `email` VARCHAR(120) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(120) NOT NULL,
    `role` ENUM('hr_admin', 'supervisor', 'dept_coordinator', 'dept_head', 'safety_officer') NOT NULL DEFAULT 'supervisor',
    `department` VARCHAR(80) NULL,
    `plant_location` VARCHAR(80) DEFAULT 'Manesar Plant',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_users_username` (`username`),
    INDEX `idx_users_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Contractors Table (Vendor Management)
CREATE TABLE IF NOT EXISTS `contractors` (
    `id` VARCHAR(50) PRIMARY KEY, -- e.g. VEND-SIS-01
    `agency_name` VARCHAR(150) NOT NULL,
    `contact_person` VARCHAR(120) NOT NULL,
    `phone` VARCHAR(20) NOT NULL,
    `email` VARCHAR(120) NOT NULL,
    `active_workers` INT DEFAULT 0,
    `compliance_score` DECIMAL(5,2) DEFAULT 95.00,
    `rating` DECIMAL(3,2) DEFAULT 4.50,
    `status` ENUM('Active', 'Suspended', 'Under Review') DEFAULT 'Active',
    `address` TEXT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_contractors_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Employees Table (Permanent, Flexi, Contractual)
CREATE TABLE IF NOT EXISTS `employees` (
    `id` VARCHAR(50) PRIMARY KEY, -- e.g. MSIL-EMP-1001, MSIL-FLX-2001
    `full_name` VARCHAR(120) NOT NULL,
    `email` VARCHAR(120) NULL,
    `phone` VARCHAR(20) NULL,
    `department` VARCHAR(80) NOT NULL,
    `designation` VARCHAR(100) NOT NULL,
    `employment_type` ENUM('Permanent', 'Flexi', 'Contractual') NOT NULL,
    `experience_years` DECIMAL(4,1) DEFAULT 1.0,
    `availability_status` ENUM('Available', 'Allocated', 'On Leave', 'In Shift') DEFAULT 'Available',
    `shift` VARCHAR(30) DEFAULT 'Shift A',
    `plant_location` VARCHAR(80) DEFAULT 'Manesar Plant',
    `hourly_rate` DECIMAL(8,2) DEFAULT 180.00,
    `contractor_id` VARCHAR(50) NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_emp_department` (`department`),
    INDEX `idx_emp_type` (`employment_type`),
    INDEX `idx_emp_availability` (`availability_status`),
    INDEX `idx_emp_shift` (`shift`),
    CONSTRAINT `fk_emp_contractor` FOREIGN KEY (`contractor_id`) REFERENCES `contractors` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Employee Skills Table (Skill Matrix & Competencies)
CREATE TABLE IF NOT EXISTS `employee_skills` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `employee_id` VARCHAR(50) NOT NULL,
    `skill_name` VARCHAR(100) NOT NULL,
    `proficiency_level` ENUM('Beginner', 'Intermediate', 'Expert', 'Master') DEFAULT 'Intermediate',
    `years_experience` DECIMAL(4,1) DEFAULT 1.0,
    `is_primary` BOOLEAN DEFAULT FALSE,
    INDEX `idx_skill_name` (`skill_name`),
    CONSTRAINT `fk_skill_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Flexi Allocations Table (Dynamic Workforce Redeployment)
CREATE TABLE IF NOT EXISTS `flexi_allocations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `employee_id` VARCHAR(50) NOT NULL,
    `from_department` VARCHAR(80) NOT NULL,
    `to_department` VARCHAR(80) NOT NULL,
    `shift` VARCHAR(30) DEFAULT 'Shift A',
    `assigned_date` DATE NOT NULL,
    `release_date` DATE NULL,
    `assigned_by` VARCHAR(120) NULL,
    `reason` TEXT NULL,
    `status` ENUM('Active', 'Completed', 'Cancelled') DEFAULT 'Active',
    INDEX `idx_alloc_status` (`status`),
    CONSTRAINT `fk_alloc_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Attendance Table (Daily Shift Logging)
CREATE TABLE IF NOT EXISTS `attendance` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `employee_id` VARCHAR(50) NOT NULL,
    `date` DATE NOT NULL,
    `shift` VARCHAR(30) DEFAULT 'Shift A',
    `check_in_time` VARCHAR(10) NULL,
    `check_out_time` VARCHAR(10) NULL,
    `status` ENUM('Present', 'Absent', 'Late', 'Half Day', 'Overtime', 'On Leave') DEFAULT 'Present',
    `hours_worked` DECIMAL(4,2) DEFAULT 8.00,
    `overtime_hours` DECIMAL(4,2) DEFAULT 0.00,
    `department` VARCHAR(80) NULL,
    INDEX `idx_att_date` (`date`),
    INDEX `idx_att_status` (`status`),
    INDEX `idx_att_dept` (`department`),
    CONSTRAINT `fk_att_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. Gate Passes Table (5-Stage Security & Access Control)
CREATE TABLE IF NOT EXISTS `gate_passes` (
    `id` VARCHAR(50) PRIMARY KEY, -- e.g. GP-2026-0819-01
    `worker_name` VARCHAR(120) NOT NULL,
    `worker_type` ENUM('Flexi', 'Contractual', 'Visitor', 'Vendor Specialist') DEFAULT 'Contractual',
    `employee_id` VARCHAR(50) NULL,
    `contractor_id` VARCHAR(50) NULL,
    `department` VARCHAR(80) NOT NULL,
    `purpose` VARCHAR(255) NOT NULL,
    `request_date` DATE NOT NULL,
    `validity_from` DATETIME NOT NULL,
    `validity_to` DATETIME NOT NULL,
    `status` ENUM('Pending', 'Approved', 'Rejected', 'In Review', 'Expired') DEFAULT 'Pending',
    `current_stage` INT DEFAULT 1, -- 1: Dept Coord, 2: Dept Head, 3: SCA/Compliance, 4: Vigilance, 5: Safety
    `plant_gate` VARCHAR(50) DEFAULT 'Gate No. 3 (North)',
    `escort_name` VARCHAR(120) NULL,
    `created_by` VARCHAR(120) NULL,
    `remarks` TEXT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_gp_status` (`status`),
    INDEX `idx_gp_stage` (`current_stage`),
    INDEX `idx_gp_dept` (`department`),
    CONSTRAINT `fk_gp_contractor` FOREIGN KEY (`contractor_id`) REFERENCES `contractors` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Gate Pass Approvals Audit Trail
CREATE TABLE IF NOT EXISTS `gate_pass_approvals` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `gate_pass_id` VARCHAR(50) NOT NULL,
    `stage_number` INT NOT NULL,
    `stage_name` VARCHAR(100) NOT NULL,
    `approver_name` VARCHAR(120) NULL,
    `approver_role` VARCHAR(80) NULL,
    `status` ENUM('Pending', 'Approved', 'Rejected', 'Skipped') DEFAULT 'Pending',
    `comments` TEXT NULL,
    `action_date` DATETIME NULL,
    INDEX `idx_gpa_pass_id` (`gate_pass_id`),
    CONSTRAINT `fk_gpa_pass` FOREIGN KEY (`gate_pass_id`) REFERENCES `gate_passes` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. Compliance Records Table (Statutory & Legal Verification)
CREATE TABLE IF NOT EXISTS `compliance_records` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `contractor_id` VARCHAR(50) NULL,
    `employee_id` VARCHAR(50) NULL,
    `document_type` VARCHAR(100) NOT NULL,
    `document_number` VARCHAR(100) NULL,
    `issue_date` DATE NOT NULL,
    `expiry_date` DATE NOT NULL,
    `verification_status` ENUM('Verified', 'Expiring Soon', 'Expired', 'Action Required') DEFAULT 'Verified',
    `remarks` TEXT NULL,
    `document_url` VARCHAR(255) NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_comp_expiry` (`expiry_date`),
    INDEX `idx_comp_status` (`verification_status`),
    CONSTRAINT `fk_comp_contractor` FOREIGN KEY (`contractor_id`) REFERENCES `contractors` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_comp_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10. Workforce Predictions Table (AI Random Forest Headcount Projections)
CREATE TABLE IF NOT EXISTS `workforce_predictions` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `department` VARCHAR(80) NOT NULL,
    `prediction_date` DATE NOT NULL,
    `shift` VARCHAR(30) DEFAULT 'Shift A',
    `target_production_units` INT NOT NULL,
    `expected_absenteeism_pct` DECIMAL(4,2) DEFAULT 5.00,
    `predicted_headcount` INT NOT NULL,
    `available_headcount` INT NOT NULL,
    `workforce_gap` INT NOT NULL,
    `status` ENUM('Shortage', 'Surplus', 'Balanced') DEFAULT 'Balanced',
    `recommendation_notes` TEXT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_wp_dept_date` (`department`, `prediction_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 11. Anomaly Logs Table (AI Isolation Forest Operational Outliers)
CREATE TABLE IF NOT EXISTS `anomaly_logs` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `incident_id` VARCHAR(50) UNIQUE NOT NULL,
    `entity_type` VARCHAR(50) NOT NULL,
    `entity_id` VARCHAR(50) NOT NULL,
    `anomaly_type` VARCHAR(100) NOT NULL,
    `severity` ENUM('Critical', 'High', 'Medium', 'Low') DEFAULT 'Medium',
    `anomaly_score` DECIMAL(6,4) DEFAULT -0.4500,
    `description` TEXT NOT NULL,
    `status` ENUM('Active', 'Under Investigation', 'Resolved') DEFAULT 'Active',
    `detected_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `resolved_at` DATETIME NULL,
    `resolution_notes` TEXT NULL,
    INDEX `idx_anom_severity` (`severity`),
    INDEX `idx_anom_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
