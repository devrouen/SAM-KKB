import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  Alert,
  Switch,
} from 'react-native';
import { Picker } from '@react-native-picker/picker';

export default function ExpenseFormScreen({ route, navigation }) {
  const { groupData } = route.params;
  const [title, setTitle] = useState('');
  const [totalCost, setTotalCost] = useState('');

  // Who paid tracking
  const [payers, setPayers] = useState(
    groupData.members.map(m => ({ ...m, isPaying: false, amount: '' }))
  );

  // Split among tracking
  const [participants, setParticipants] = useState(
    groupData.members.map(m => ({ ...m, isParticipant: true }))
  );

  // Personal items
  const [personalItems, setPersonalItems] = useState([]);
  const [itemMemberId, setItemMemberId] = useState(groupData.members[0]?.id);
  const [itemName, setItemName] = useState('');
  const [itemCost, setItemCost] = useState('');

  // Change holder (for Over mode)
  const [changeHolder, setChangeHolder] = useState(groupData.members[0]?.id);

  const togglePayer = (index) => {
    const newPayers = [...payers];
    newPayers[index].isPaying = !newPayers[index].isPaying;
    if (!newPayers[index].isPaying) {
      newPayers[index].amount = '';
    }
    setPayers(newPayers);
  };

  const updatePayerAmount = (index, amount) => {
    const newPayers = [...payers];
    newPayers[index].amount = amount;
    setPayers(newPayers);
  };

  const toggleParticipant = (index) => {
    const newParticipants = [...participants];
    newParticipants[index].isParticipant = !newParticipants[index].isParticipant;
    setParticipants(newParticipants);
  };

  const addPersonalItem = () => {
    if (!itemName.trim() || !itemCost || parseFloat(itemCost) <= 0) {
      Alert.alert('Error', 'Please enter valid item name and cost');
      return;
    }

    const member = groupData.members.find(m => m.id === itemMemberId);
    setPersonalItems([
      ...personalItems,
      {
        member_id: itemMemberId,
        member_name: member.name,
        item_name: itemName,
        item_cost: parseFloat(itemCost),
      },
    ]);

    setItemName('');
    setItemCost('');
  };

  const removePersonalItem = (index) => {
    setPersonalItems(personalItems.filter((_, i) => i !== index));
  };

  const getRemainingBalance = () => {
    const total = parseFloat(totalCost) || 0;
    const paid = payers.reduce((sum, p) => {
      if (p.isPaying) {
        return sum + (parseFloat(p.amount) || 0);
      }
      return sum;
    }, 0);
    return total - paid;
  };

  const handleSubmit = () => {
    // Validation
    if (!title.trim()) {
      Alert.alert('Error', 'Please enter expense title');
      return;
    }

    const cost = parseFloat(totalCost);
    if (!cost || cost <= 0) {
      Alert.alert('Error', 'Please enter valid total cost');
      return;
    }

    const activePayers = payers.filter(p => p.isPaying && parseFloat(p.amount) > 0);
    if (activePayers.length === 0) {
      Alert.alert('Error', 'Please select at least one payer with an amount');
      return;
    }

    const activeParticipants = participants.filter(p => p.isParticipant);
    if (activeParticipants.length === 0) {
      Alert.alert('Error', 'Please select at least one participant');
      return;
    }

    // Validate payment total for Exact mode
    if (groupData.mode === 'Exact') {
      const totalPaid = activePayers.reduce((sum, p) => sum + parseFloat(p.amount), 0);
      if (Math.abs(totalPaid - cost) > 0.01) {
        Alert.alert(
          'Error',
          `In Exact mode, total paid (₱${totalPaid.toFixed(2)}) must equal expense cost (₱${cost.toFixed(2)})`
        );
        return;
      }
    }

    // Generate unique ID for expense
    const expenseId = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

    // Build expense object
    const expense = {
      id: expenseId,
      title: title,
      total_cost: cost,
      paid_by: activePayers.map(p => ({
        member_id: p.id,
        amount: parseFloat(p.amount),
      })),
      shared_among: activeParticipants.map(p => p.id),
      personal_items: personalItems.map(item => ({
        member_id: item.member_id,
        item_name: item.item_name,
        item_cost: item.item_cost,
      })),
      change_returns: [],
      change_holder: activePayers.length > 1 && groupData.mode === 'Over' ? changeHolder : null,
    };

    // Package data for QR code
    const qrData = {
      type: 'expense',
      group_id: groupData.group_id,
      expense: expense,
    };

    // Navigate to QR display screen
    navigation.navigate('ShowQR', { qrData });
  };

  const activePayers = payers.filter(p => p.isPaying);
  const showChangeHolder = groupData.mode === 'Over' && activePayers.length > 1;

  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Expense Details</Text>

        <Text style={styles.label}>Title:</Text>
        <TextInput
          style={styles.input}
          value={title}
          onChangeText={setTitle}
          placeholder="Enter expense title"
        />

        <Text style={styles.label}>Total Cost (₱):</Text>
        <TextInput
          style={styles.input}
          value={totalCost}
          onChangeText={setTotalCost}
          placeholder="0.00"
          keyboardType="decimal-pad"
        />

        {groupData.mode === 'Exact' && (
          <View style={styles.balanceContainer}>
            <Text
              style={[
                styles.balanceText,
                getRemainingBalance() > 0.01
                  ? styles.balancePositive
                  : getRemainingBalance() < -0.01
                  ? styles.balanceNegative
                  : styles.balanceZero,
              ]}
            >
              {getRemainingBalance() > 0.01
                ? `Remaining: ₱${getRemainingBalance().toFixed(2)}`
                : getRemainingBalance() < -0.01
                ? `OVERPAID by: ₱${Math.abs(getRemainingBalance()).toFixed(2)}`
                : '✓ Balance Matched!'}
            </Text>
          </View>
        )}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Who Paid?</Text>
        {payers.map((payer, index) => (
          <View key={payer.id} style={styles.row}>
            <Switch
              value={payer.isPaying}
              onValueChange={() => togglePayer(index)}
            />
            <Text style={styles.rowLabel}>{payer.name}</Text>
            {payer.isPaying && (
              <TextInput
                style={styles.smallInput}
                value={payer.amount}
                onChangeText={(text) => updatePayerAmount(index, text)}
                placeholder="Amount"
                keyboardType="decimal-pad"
              />
            )}
          </View>
        ))}

        {showChangeHolder && (
          <View style={styles.changeHolderSection}>
            <Text style={styles.label}>Change Holder:</Text>
            <Picker
              selectedValue={changeHolder}
              onValueChange={setChangeHolder}
              style={styles.picker}
            >
              {groupData.members.map(member => (
                <Picker.Item key={member.id} label={member.name} value={member.id} />
              ))}
            </Picker>
          </View>
        )}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Split Among</Text>
        {participants.map((participant, index) => (
          <View key={participant.id} style={styles.row}>
            <Switch
              value={participant.isParticipant}
              onValueChange={() => toggleParticipant(index)}
            />
            <Text style={styles.rowLabel}>{participant.name}</Text>
          </View>
        ))}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Personal Items</Text>

        <View style={styles.itemForm}>
          <Text style={styles.label}>Member:</Text>
          <Picker
            selectedValue={itemMemberId}
            onValueChange={setItemMemberId}
            style={styles.picker}
          >
            {groupData.members.map(member => (
              <Picker.Item key={member.id} label={member.name} value={member.id} />
            ))}
          </Picker>

          <Text style={styles.label}>Item Name:</Text>
          <TextInput
            style={styles.input}
            value={itemName}
            onChangeText={setItemName}
            placeholder="Enter item name"
          />

          <Text style={styles.label}>Cost (₱):</Text>
          <TextInput
            style={styles.input}
            value={itemCost}
            onChangeText={setItemCost}
            placeholder="0.00"
            keyboardType="decimal-pad"
          />

          <TouchableOpacity style={styles.addButton} onPress={addPersonalItem}>
            <Text style={styles.buttonText}>Add Item</Text>
          </TouchableOpacity>
        </View>

        {personalItems.map((item, index) => (
          <View key={index} style={styles.itemRow}>
            <Text style={styles.itemText}>
              {item.member_name}: {item.item_name} - ₱{item.item_cost.toFixed(2)}
            </Text>
            <TouchableOpacity onPress={() => removePersonalItem(index)}>
              <Text style={styles.removeText}>Remove</Text>
            </TouchableOpacity>
          </View>
        ))}
      </View>

      <TouchableOpacity style={styles.submitButton} onPress={handleSubmit}>
        <Text style={styles.buttonText}>Generate QR Code</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  section: {
    backgroundColor: 'white',
    margin: 10,
    padding: 15,
    borderRadius: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 15,
  },
  label: {
    fontSize: 14,
    color: '#555',
    marginBottom: 5,
    marginTop: 10,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: '#fff',
  },
  smallInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 10,
    fontSize: 14,
    marginLeft: 10,
  },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10,
  },
  rowLabel: {
    flex: 1,
    fontSize: 16,
    color: '#333',
    marginLeft: 10,
  },
  balanceContainer: {
    marginTop: 10,
    padding: 10,
    borderRadius: 8,
    backgroundColor: '#f0f0f0',
  },
  balanceText: {
    fontSize: 16,
    fontWeight: 'bold',
    textAlign: 'center',
  },
  balancePositive: {
    color: '#2196F3',
  },
  balanceNegative: {
    color: '#f44336',
  },
  balanceZero: {
    color: '#4CAF50',
  },
  changeHolderSection: {
    marginTop: 15,
    paddingTop: 15,
    borderTopWidth: 1,
    borderTopColor: '#ddd',
  },
  picker: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
  },
  itemForm: {
    marginBottom: 15,
  },
  addButton: {
    backgroundColor: '#2196F3',
    padding: 12,
    borderRadius: 8,
    alignItems: 'center',
    marginTop: 10,
  },
  itemRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 10,
    backgroundColor: '#f9f9f9',
    borderRadius: 8,
    marginBottom: 8,
  },
  itemText: {
    flex: 1,
    fontSize: 14,
    color: '#333',
  },
  removeText: {
    color: '#f44336',
    fontWeight: 'bold',
  },
  submitButton: {
    backgroundColor: '#4CAF50',
    padding: 15,
    borderRadius: 8,
    alignItems: 'center',
    margin: 10,
    marginBottom: 30,
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
