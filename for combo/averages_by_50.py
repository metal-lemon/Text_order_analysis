import csv

input_file = r"C:\Users\Lapushka\Desktop\mandarin_app\data_analysis_proj\for combo\combined_coverage.csv"
output_file = r"C:\Users\Lapushka\Desktop\mandarin_app\data_analysis_proj\for combo\averages_by_50.csv"

with open(input_file, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    headers = reader.fieldnames
    data = list(reader)

group_size = 50
results = []

for i in range(0, len(data), group_size):
    group = data[i:i+group_size]
    start_lesson = i + 1
    end_lesson = i + group_size
    if end_lesson > len(data):
        end_lesson = len(data)
    
    lesson_label = f"{start_lesson}-{end_lesson}"
    
    row = {'lesson': lesson_label}
    for col in headers[1:]:
        values = [float(r[col]) for r in group if r[col].strip()]
        avg = sum(values) / len(values) if values else 0
        row[col] = round(avg, 2)
    
    results.append(row)

with open(output_file, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(results)

print(f"Output written to {output_file}")