import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import QRCode from 'react-native-qrcode-svg';

export default function ShowQRScreen({ route, navigation }) {
  const { qrData } = route.params;
  const expense = qrData.expense;

  const jsonData = JSON.stringify(qrData);

  const handleDone = () => {
    // Navigate back to home screen
    navigation.reset({
      index: 0,
      routes: [{ name: 'Home' }],
    });
  };

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Expense QR Code</Text>
        <Text style={styles.subtitle}>
          Scan this QR code with the desktop app to import the expense
        </Text>
      </View>

      <View style={styles.qrContainer}>
        <QRCode value={jsonData} size={300} />
      </View>

      <View style={styles.detailsCard}>
        <Text style={styles.detailsTitle}>Expense Details:</Text>
        <Text style={styles.detailItem}>
          <Text style={styles.detailLabel}>Title: </Text>
          {expense.title}
        </Text>
        <Text style={styles.detailItem}>
          <Text style={styles.detailLabel}>Total Cost: </Text>
          ₱{expense.total_cost.toFixed(2)}
        </Text>

        <Text style={styles.detailSectionTitle}>Paid By:</Text>
        {expense.paid_by.map((payment, index) => (
          <Text key={index} style={styles.detailSubItem}>
            • Amount: ₱{payment.amount.toFixed(2)}
          </Text>
        ))}

        {expense.personal_items.length > 0 && (
          <>
            <Text style={styles.detailSectionTitle}>Personal Items:</Text>
            {expense.personal_items.map((item, index) => (
              <Text key={index} style={styles.detailSubItem}>
                • {item.item_name}: ₱{item.item_cost.toFixed(2)}
              </Text>
            ))}
          </>
        )}
      </View>

      <TouchableOpacity style={styles.doneButton} onPress={handleDone}>
        <Text style={styles.buttonText}>Done</Text>
      </TouchableOpacity>

      <Text style={styles.instruction}>
        Keep this screen open while scanning with the desktop app
      </Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 20,
    backgroundColor: '#f5f5f5',
    alignItems: 'center',
  },
  header: {
    alignItems: 'center',
    marginBottom: 30,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 10,
  },
  subtitle: {
    fontSize: 14,
    color: '#666',
    textAlign: 'center',
    paddingHorizontal: 20,
  },
  qrContainer: {
    backgroundColor: 'white',
    padding: 20,
    borderRadius: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 5,
    marginBottom: 30,
  },
  detailsCard: {
    backgroundColor: 'white',
    padding: 20,
    borderRadius: 10,
    width: '100%',
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  detailsTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 15,
  },
  detailItem: {
    fontSize: 16,
    color: '#555',
    marginBottom: 8,
  },
  detailLabel: {
    fontWeight: 'bold',
    color: '#333',
  },
  detailSectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    marginTop: 15,
    marginBottom: 8,
  },
  detailSubItem: {
    fontSize: 14,
    color: '#666',
    marginLeft: 10,
    marginBottom: 5,
  },
  doneButton: {
    backgroundColor: '#4CAF50',
    padding: 15,
    borderRadius: 8,
    width: '100%',
    alignItems: 'center',
    marginBottom: 15,
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  instruction: {
    fontSize: 12,
    color: '#999',
    textAlign: 'center',
    fontStyle: 'italic',
  },
});
