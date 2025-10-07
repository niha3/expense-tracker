$(document).ready(function() {
  $('#expenseForm').on('submit', function(e) {
    let date = $('#date').val().trim();
    let category = $('#category').val().trim();
    let amount = $('#amount').val().trim();
    $('#formAlert').html('');

    if (!date || !category) {
      e.preventDefault();
      $('#formAlert').html('<div class="alert alert-danger">Please provide date and category.</div>');
      return;
    }
    if (!amount || isNaN(amount) || parseFloat(amount) <= 0) {
      e.preventDefault();
      $('#formAlert').html('<div class="alert alert-danger">Enter a valid amount greater than 0.</div>');
      return;
    }
    // show small UI effect: disable button to prevent double submits
    $(this).find('button[type=submit]').prop('disabled', true).text('Adding...');
  });

  // fade out success message (on success page)
  setTimeout(function(){ $('#successMsg').fadeOut(800); }, 3000);
});
