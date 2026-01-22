#!/usr/bin/env python3
"""
Detailed analysis of how specific activities and special needs 
affect the items generated in the web interface
"""

import requests
import json
import time

WEB_BASE_URL = "http://localhost:8081"

class DetailedItemAnalyzer:
    def __init__(self):
        self.baseline_items = None
        self.detailed_comparisons = []
        
    def get_baseline(self):
        """Get baseline items with minimal activities and no special needs"""
        print("📊 ESTABLISHING BASELINE")
        print("=" * 30)
        
        baseline_params = {
            "travel_type": "International",
            "source": "New York",
            "destination": "Paris",
            "duration_days": 5,
            "purpose": "Leisure Trip",
            "luggage_types": ["Carry-On"],
            "accommodation": "Hotel or Resort",
            "gender": "Male",
            "age": 30,
            "activities": [],  # No activities
            "special_needs": "None",  # No special needs
            "user_id": "baseline_test"
        }
        
        response = requests.post(
            f"{WEB_BASE_URL}/packing_checklist/generate/",
            json=baseline_params,
            headers={'Content-Type': 'application/json'},
            timeout=20
        )
        
        if response.status_code == 200 and response.json().get('success'):
            checklist = response.json()['checklist']
            self.baseline_items = {item['item_id']: item for item in checklist['items']}
            print(f"✅ Baseline established with {len(self.baseline_items)} items")
            return True
        else:
            print(f"❌ Failed to establish baseline")
            return False
    
    def test_activity_impact(self):
        """Test how each activity affects items compared to baseline"""
        print(f"\n🎯 TESTING ACTIVITY IMPACT")
        print("=" * 40)
        
        activities_to_test = [
            "Hiking",
            "Camping", 
            "Snow Sports",
            "Water Sports",
            "Business Events",
            "Fitness Activities",
            "Photography",
            "Weddings or Ceremonies",
            "Wildlife & Nature"
        ]
        
        for activity in activities_to_test:
            print(f"\n📋 Testing Activity: {activity}")
            
            activity_params = {
                "travel_type": "International",
                "source": "New York",
                "destination": "Paris",
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "accommodation": "Hotel or Resort",
                "gender": "Male",
                "age": 30,
                "activities": [activity],
                "special_needs": "None",
                "user_id": f"activity_test_{activity.lower().replace(' ', '_')}"
            }
            
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=activity_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if response.status_code == 200 and response.json().get('success'):
                checklist = response.json()['checklist']
                activity_items = {item['item_id']: item for item in checklist['items']}
                
                # Compare with baseline
                comparison = self.compare_item_sets(
                    self.baseline_items, 
                    activity_items, 
                    f"Activity: {activity}"
                )
                
                self.detailed_comparisons.append(comparison)
                self.print_comparison_summary(comparison)
            else:
                print(f"   ❌ Failed to test {activity}")
    
    def test_special_needs_impact(self):
        """Test how each special need affects items compared to baseline"""
        print(f"\n💝 TESTING SPECIAL NEEDS IMPACT")
        print("=" * 40)
        
        special_needs_to_test = [
            "Medical Needs",
            "Accessibility Needs",
            "Pregnancy Needs",
            "With Infant",
            "With Child",
            "With Pet",
            "Athlete Equipment",
            "Service Animal",
            "Senior Traveler"
        ]
        
        for special_need in special_needs_to_test:
            print(f"\n🏥 Testing Special Need: {special_need}")
            
            special_need_params = {
                "travel_type": "International",
                "source": "New York",
                "destination": "Paris",
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "accommodation": "Hotel or Resort",
                "gender": "Male",
                "age": 30,
                "activities": [],  # No activities to isolate special needs impact
                "special_needs": special_need,
                "user_id": f"special_need_test_{special_need.lower().replace(' ', '_')}"
            }
            
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=special_need_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if response.status_code == 200 and response.json().get('success'):
                checklist = response.json()['checklist']
                special_need_items = {item['item_id']: item for item in checklist['items']}
                
                # Compare with baseline
                comparison = self.compare_item_sets(
                    self.baseline_items, 
                    special_need_items, 
                    f"Special Need: {special_need}"
                )
                
                self.detailed_comparisons.append(comparison)
                self.print_comparison_summary(comparison)
            else:
                print(f"   ❌ Failed to test {special_need}")
    
    def compare_item_sets(self, baseline_items, test_items, test_name):
        """Compare two sets of items and return detailed analysis"""
        baseline_ids = set(baseline_items.keys())
        test_ids = set(test_items.keys())
        
        # Find differences
        added_items = test_ids - baseline_ids
        removed_items = baseline_ids - test_ids
        common_items = baseline_ids & test_ids
        
        # Analyze added items
        added_analysis = []
        for item_id in added_items:
            item = test_items[item_id]
            added_analysis.append({
                'id': item_id,
                'name': item['name'],
                'category': item['category'],
                'criticality': item['criticality'],
                'reasons': item.get('reasons', [])
            })
        
        # Analyze removed items  
        removed_analysis = []
        for item_id in removed_items:
            item = baseline_items[item_id]
            removed_analysis.append({
                'id': item_id,
                'name': item['name'],
                'category': item['category'],
                'criticality': item['criticality']
            })
        
        # Analyze quantity/criticality changes in common items
        changed_items = []
        for item_id in common_items:
            baseline_item = baseline_items[item_id]
            test_item = test_items[item_id]
            
            changes = []
            if baseline_item['quantity'] != test_item['quantity']:
                changes.append(f"quantity: {baseline_item['quantity']} → {test_item['quantity']}")
            if baseline_item['criticality'] != test_item['criticality']:
                changes.append(f"criticality: {baseline_item['criticality']} → {test_item['criticality']}")
            
            if changes:
                changed_items.append({
                    'id': item_id,
                    'name': test_item['name'],
                    'changes': changes
                })
        
        return {
            'test_name': test_name,
            'baseline_count': len(baseline_items),
            'test_count': len(test_items),
            'added_count': len(added_items),
            'removed_count': len(removed_items),
            'changed_count': len(changed_items),
            'added_items': added_analysis,
            'removed_items': removed_analysis,
            'changed_items': changed_items,
            'net_change': len(test_items) - len(baseline_items)
        }
    
    def print_comparison_summary(self, comparison):
        """Print a summary of the comparison"""
        print(f"   📊 {comparison['baseline_count']} → {comparison['test_count']} items "
              f"({comparison['net_change']:+d} net change)")
        
        if comparison['added_count'] > 0:
            print(f"   ➕ Added {comparison['added_count']} items:")
            for item in comparison['added_items'][:5]:  # Show first 5
                reasons = ', '.join(item['reasons'][:2]) if item['reasons'] else 'No reason'
                print(f"      • {item['name']} ({item['category']}, {item['criticality']}) - {reasons}")
            if len(comparison['added_items']) > 5:
                print(f"      ... and {len(comparison['added_items'])-5} more")
        
        if comparison['removed_count'] > 0:
            print(f"   ➖ Removed {comparison['removed_count']} items:")
            for item in comparison['removed_items'][:3]:  # Show first 3
                print(f"      • {item['name']} ({item['category']}, {item['criticality']})")
            if len(comparison['removed_items']) > 3:
                print(f"      ... and {len(comparison['removed_items'])-3} more")
        
        if comparison['changed_count'] > 0:
            print(f"   🔄 Changed {comparison['changed_count']} items:")
            for item in comparison['changed_items'][:3]:  # Show first 3
                changes_str = ', '.join(item['changes'])
                print(f"      • {item['name']}: {changes_str}")
    
    def generate_impact_report(self):
        """Generate comprehensive impact analysis report"""
        print(f"\n📋 DETAILED IMPACT ANALYSIS REPORT")
        print("=" * 50)
        
        # Separate activity and special needs comparisons
        activity_comparisons = [c for c in self.detailed_comparisons if c['test_name'].startswith('Activity:')]
        special_need_comparisons = [c for c in self.detailed_comparisons if c['test_name'].startswith('Special Need:')]
        
        print(f"\n🎯 ACTIVITY IMPACT ANALYSIS")
        print("   " + "=" * 30)
        
        # Analyze activity impact patterns
        if activity_comparisons:
            # Find most impactful activities
            activity_impacts = [(c['test_name'], c['added_count'], c['net_change']) 
                              for c in activity_comparisons]
            activity_impacts.sort(key=lambda x: x[1], reverse=True)
            
            print(f"   Most Item-Adding Activities:")
            for test_name, added, net in activity_impacts[:5]:
                activity_name = test_name.replace('Activity: ', '')
                print(f"     {activity_name}: +{added} items (net {net:+d})")
            
            # Analyze categories most affected by activities
            activity_category_impact = {}
            for comparison in activity_comparisons:
                activity_name = comparison['test_name'].replace('Activity: ', '')
                for item in comparison['added_items']:
                    category = item['category']
                    if category not in activity_category_impact:
                        activity_category_impact[category] = []
                    activity_category_impact[category].append(activity_name)
            
            print(f"\n   Categories Most Affected by Activities:")
            for category, activities in activity_category_impact.items():
                if len(activities) >= 3:  # Categories affected by 3+ activities
                    print(f"     {category}: Affected by {len(activities)} activities ({', '.join(list(set(activities))[:3])}...)")
        
        print(f"\n💝 SPECIAL NEEDS IMPACT ANALYSIS")
        print("   " + "=" * 35)
        
        if special_need_comparisons:
            # Find most impactful special needs
            special_need_impacts = [(c['test_name'], c['added_count'], c['net_change']) 
                                   for c in special_need_comparisons]
            special_need_impacts.sort(key=lambda x: x[1], reverse=True)
            
            print(f"   Most Item-Adding Special Needs:")
            for test_name, added, net in special_need_impacts[:5]:
                need_name = test_name.replace('Special Need: ', '')
                print(f"     {need_name}: +{added} items (net {net:+d})")
            
            # Find specific items added by special needs
            special_items_analysis = {}
            for comparison in special_need_comparisons:
                need_name = comparison['test_name'].replace('Special Need: ', '')
                for item in comparison['added_items']:
                    item_name = item['name']
                    if item_name not in special_items_analysis:
                        special_items_analysis[item_name] = []
                    special_items_analysis[item_name].append(need_name)
            
            # Find items that appear for multiple special needs
            print(f"\n   Items Added by Multiple Special Needs:")
            for item_name, needs in special_items_analysis.items():
                if len(needs) >= 2:
                    print(f"     {item_name}: {', '.join(needs)}")
        
        # Overall impact summary
        print(f"\n📈 OVERALL IMPACT SUMMARY")
        print("   " + "=" * 25)
        
        total_added = sum(c['added_count'] for c in self.detailed_comparisons)
        total_removed = sum(c['removed_count'] for c in self.detailed_comparisons)
        total_changed = sum(c['changed_count'] for c in self.detailed_comparisons)
        
        print(f"   Total Items Added Across All Tests: {total_added}")
        print(f"   Total Items Removed Across All Tests: {total_removed}")
        print(f"   Total Items Changed Across All Tests: {total_changed}")
        
        avg_baseline = len(self.baseline_items)
        avg_activity_change = sum(c['net_change'] for c in activity_comparisons) / len(activity_comparisons) if activity_comparisons else 0
        avg_special_need_change = sum(c['net_change'] for c in special_need_comparisons) / len(special_need_comparisons) if special_need_comparisons else 0
        
        print(f"   Baseline Items: {avg_baseline}")
        print(f"   Average Activity Impact: {avg_activity_change:+.1f} items")
        print(f"   Average Special Need Impact: {avg_special_need_change:+.1f} items")
        
        # Effectiveness assessment
        activity_effectiveness = len([c for c in activity_comparisons if c['added_count'] > 0]) / len(activity_comparisons) * 100 if activity_comparisons else 0
        special_need_effectiveness = len([c for c in special_need_comparisons if c['added_count'] > 0]) / len(special_need_comparisons) * 100 if special_need_comparisons else 0
        
        print(f"\n✅ EFFECTIVENESS ASSESSMENT")
        print(f"   Activities that add items: {activity_effectiveness:.0f}%")
        print(f"   Special needs that add items: {special_need_effectiveness:.0f}%")

def main():
    """Run detailed item analysis"""
    print("🔍 DETAILED ITEM ANALYSIS TEST SUITE")
    print("=" * 50)
    
    analyzer = DetailedItemAnalyzer()
    
    try:
        # Establish baseline
        if not analyzer.get_baseline():
            print("❌ Failed to establish baseline - cannot continue")
            return False
        
        # Test activity impacts
        analyzer.test_activity_impact()
        
        # Test special needs impacts
        analyzer.test_special_needs_impact()
        
        # Generate comprehensive report
        analyzer.generate_impact_report()
        
        print(f"\n🎊 DETAILED ANALYSIS COMPLETE!")
        print(f"✅ Successfully analyzed impact of all activities and special needs")
        print(f"✅ Generated detailed comparison reports")
        print(f"✅ Identified patterns in item generation behavior")
        
        return True
        
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)